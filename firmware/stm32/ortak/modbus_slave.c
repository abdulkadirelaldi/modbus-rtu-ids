/* modbus_slave.c — Modbus RTU slave protokol motoru. Bkz. modbus_slave.h */
#include "modbus_slave.h"
#include "uygulama.h"

/* ---- Modbus fonksiyon kodları ---- */
#define FC_COIL_OKU     0x01
#define FC_HOLDING_OKU  0x03
#define FC_INPUT_OKU    0x04
#define FC_COIL_YAZ     0x05
#define FC_HOLDING_YAZ  0x06
#define FC_COKLU_YAZ    0x10   /* 16 */

/* ---- İstisna kodları ---- */
#define IST_FONKSIYON   0x01   /* desteklenmeyen fonksiyon */
#define IST_ADRES       0x02   /* yasadışı veri adresi */
#define IST_DEGER       0x03   /* yasadışı veri değeri */

#define YAYIN_ADRES     0x00   /* 0 = tüm slave'ler; cevap verilmez */

uint16_t modbus_crc(const uint8_t *veri, size_t n)
{
    uint16_t crc = 0xFFFF;
    for (size_t i = 0; i < n; i++) {
        crc ^= veri[i];
        for (int j = 0; j < 8; j++)
            crc = (crc & 1) ? (crc >> 1) ^ 0xA001 : (crc >> 1);
    }
    return crc;
}

/* Gövdeye (govde_uz bayt) CRC ekler, toplam uzunluğu döndürür.
 * Modbus kuralı: önce düşük bayt. */
static size_t crc_ekle(uint8_t *cvp, size_t govde_uz)
{
    uint16_t crc = modbus_crc(cvp, govde_uz);
    cvp[govde_uz]     = (uint8_t)(crc & 0xFF);
    cvp[govde_uz + 1] = (uint8_t)(crc >> 8);
    return govde_uz + 2;
}

/* [id][fc|0x80][kod] + CRC */
static size_t istisna(uint8_t *cvp, uint8_t id, uint8_t fc, uint8_t kod)
{
    cvp[0] = id;
    cvp[1] = (uint8_t)(fc | 0x80);
    cvp[2] = kod;
    return crc_ekle(cvp, 3);
}

/* FC03 holding / FC04 input: aynı biçim, farklı kaynak. */
static size_t oku_register(const uint8_t *istek, uint8_t *cvp,
                           uint8_t id, uint8_t fc)
{
    uint16_t adr = (uint16_t)(istek[2] << 8) | istek[3];
    uint16_t adet = (uint16_t)(istek[4] << 8) | istek[5];

    if (adet < 1 || adet > 125)
        return istisna(cvp, id, fc, IST_DEGER);

    /* Önce hepsinin adresi geçerli mi diye bak (yoksa tek istisna dön). */
    for (uint16_t i = 0; i < adet; i++) {
        int gecerli = 0;
        if (fc == FC_HOLDING_OKU) uyg_holding(adr + i, &gecerli);
        else                      uyg_input_reg(adr + i, &gecerli);
        if (!gecerli) return istisna(cvp, id, fc, IST_ADRES);
    }

    cvp[0] = id;
    cvp[1] = fc;
    cvp[2] = (uint8_t)(adet * 2);           /* bayt sayısı */
    size_t k = 3;
    for (uint16_t i = 0; i < adet; i++) {
        int g = 0;
        uint16_t d = (fc == FC_HOLDING_OKU) ? uyg_holding(adr + i, &g)
                                            : uyg_input_reg(adr + i, &g);
        cvp[k++] = (uint8_t)(d >> 8);
        cvp[k++] = (uint8_t)(d & 0xFF);
    }
    return crc_ekle(cvp, k);
}

/* FC01 coil oku: bitler bayta LSB-first paketlenir. */
static size_t oku_coil(const uint8_t *istek, uint8_t *cvp, uint8_t id)
{
    uint16_t adr = (uint16_t)(istek[2] << 8) | istek[3];
    uint16_t adet = (uint16_t)(istek[4] << 8) | istek[5];

    if (adet < 1 || adet > 2000)
        return istisna(cvp, id, FC_COIL_OKU, IST_DEGER);

    for (uint16_t i = 0; i < adet; i++) {
        int gecerli = 0;
        uyg_coil(adr + i, &gecerli);
        if (!gecerli) return istisna(cvp, id, FC_COIL_OKU, IST_ADRES);
    }

    uint8_t bayt = (uint8_t)((adet + 7) / 8);
    cvp[0] = id;
    cvp[1] = FC_COIL_OKU;
    cvp[2] = bayt;
    for (uint8_t b = 0; b < bayt; b++) cvp[3 + b] = 0;
    for (uint16_t i = 0; i < adet; i++) {
        int g = 0;
        if (uyg_coil(adr + i, &g))
            cvp[3 + (i / 8)] |= (uint8_t)(1 << (i % 8));
    }
    return crc_ekle(cvp, (size_t)(3 + bayt));
}

/* FC05 coil yaz: değer 0xFF00 (aç) veya 0x0000 (kapa). Cevap isteği yineler. */
static size_t yaz_coil(const uint8_t *istek, uint8_t *cvp, uint8_t id)
{
    uint16_t adr = (uint16_t)(istek[2] << 8) | istek[3];
    uint16_t deger = (uint16_t)(istek[4] << 8) | istek[5];

    if (deger != 0xFF00 && deger != 0x0000)
        return istisna(cvp, id, FC_COIL_YAZ, IST_DEGER);
    if (uyg_coil_yaz(adr, deger == 0xFF00 ? 1 : 0) != 0)
        return istisna(cvp, id, FC_COIL_YAZ, IST_ADRES);

    for (int i = 0; i < 6; i++) cvp[i] = istek[i];   /* isteği yinele */
    return crc_ekle(cvp, 6);
}

/* FC06 holding yaz. Cevap isteği yineler. */
static size_t yaz_holding(const uint8_t *istek, uint8_t *cvp, uint8_t id)
{
    uint16_t adr = (uint16_t)(istek[2] << 8) | istek[3];
    uint16_t deger = (uint16_t)(istek[4] << 8) | istek[5];

    if (uyg_holding_yaz(adr, deger) != 0)
        return istisna(cvp, id, FC_HOLDING_YAZ, IST_ADRES);

    for (int i = 0; i < 6; i++) cvp[i] = istek[i];
    return crc_ekle(cvp, 6);
}

/* FC16 çoklu holding yaz. Cevap: [id][16][adr][adet] + CRC. */
static size_t yaz_coklu(const uint8_t *istek, size_t n, uint8_t *cvp, uint8_t id)
{
    uint16_t adr = (uint16_t)(istek[2] << 8) | istek[3];
    uint16_t adet = (uint16_t)(istek[4] << 8) | istek[5];
    uint8_t bayt = istek[6];

    if (adet < 1 || adet > 123 || bayt != adet * 2)
        return istisna(cvp, id, FC_COKLU_YAZ, IST_DEGER);
    if (n < (size_t)(9 + bayt))              /* gövde + CRC yeter mi */
        return 0;

    for (uint16_t i = 0; i < adet; i++) {
        uint16_t d = (uint16_t)(istek[7 + i * 2] << 8) | istek[8 + i * 2];
        if (uyg_holding_yaz(adr + i, d) != 0)
            return istisna(cvp, id, FC_COKLU_YAZ, IST_ADRES);
    }

    cvp[0] = id; cvp[1] = FC_COKLU_YAZ;
    cvp[2] = istek[2]; cvp[3] = istek[3];
    cvp[4] = istek[4]; cvp[5] = istek[5];
    return crc_ekle(cvp, 6);
}

size_t modbus_isle(const uint8_t *istek, size_t n,
                   uint8_t *cevap, size_t cevap_max)
{
    if (n < 4) return 0;                      /* en kısa çerçeve bile değil */
    if (cevap_max < 8) return 0;              /* güvenli tampon şartı */

    uint8_t id = istek[0];
    uint8_t fc = istek[1];

    if (id != uyg_slave_id() && id != YAYIN_ADRES) return 0;  /* bize değil */

    /* CRC: gövde = istek[0..n-3], beklenen = istek[n-2](düşük), istek[n-1]. */
    uint16_t crc = modbus_crc(istek, n - 2);
    uint16_t gelen = (uint16_t)istek[n - 2] | ((uint16_t)istek[n - 1] << 8);
    if (crc != gelen) return 0;               /* bozuk -> sessiz kal */

    size_t len = 0;
    switch (fc) {
    case FC_COIL_OKU:
    case FC_HOLDING_OKU:
    case FC_INPUT_OKU:
    case FC_COIL_YAZ:
    case FC_HOLDING_YAZ:
        if (n < 8) return 0;                  /* bu beşi 8 baytlık istek */
        if (fc == FC_COIL_OKU)        len = oku_coil(istek, cevap, id);
        else if (fc == FC_HOLDING_OKU)len = oku_register(istek, cevap, id, fc);
        else if (fc == FC_INPUT_OKU)  len = oku_register(istek, cevap, id, fc);
        else if (fc == FC_COIL_YAZ)   len = yaz_coil(istek, cevap, id);
        else                          len = yaz_holding(istek, cevap, id);
        break;
    case FC_COKLU_YAZ:
        if (n < 11) return 0;                 /* id,fc,adr2,adet2,bayt + en az 2 + crc2 */
        len = yaz_coklu(istek, n, cevap, id);
        break;
    default:
        len = istisna(cevap, id, fc, IST_FONKSIYON);
        break;
    }

    /* Yayın adresine (0) cevap verilmez. */
    if (id == YAYIN_ADRES) return 0;
    return len;
}
