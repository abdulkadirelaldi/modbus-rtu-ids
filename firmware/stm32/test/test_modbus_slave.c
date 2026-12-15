/* test_modbus_slave.c — protokol motorunu DONANIMSIZ doğrular.
 *
 * modbus_slave.c'yi burada kendi sahte register'larımızla derleyip, elle
 * kurduğumuz isteklere verdiği cevapları kontrol ederiz. Kartlara yüklemeden
 * önce mantığın doğru olduğunu Mac'te gcc ile kanıtlar.
 *
 * Derle/çalıştır:
 *   cc -I ../ortak -o /tmp/t ../ortak/modbus_slave.c test_modbus_slave.c && /tmp/t
 */
#include <stdio.h>
#include <string.h>
#include "modbus_slave.h"
#include "uygulama.h"

/* ---- Sahte uygulama: id=2, 4 input / 4 holding / 4 coil ---- */
static uint16_t g_input[4]   = {1234, 5678, 0, 0};
static uint16_t g_holding[4] = {60, 0, 0, 0};
static uint8_t  g_coil[4]    = {0, 0, 0, 0};

uint8_t uyg_slave_id(void) { return 2; }
void uyg_baslat(void) {}
void uyg_guncelle(uint32_t ms) { (void)ms; }

uint16_t uyg_input_reg(uint16_t adr, int *g) {
    if (adr < 4) { *g = 1; return g_input[adr]; } *g = 0; return 0;
}
uint16_t uyg_holding(uint16_t adr, int *g) {
    if (adr < 4) { *g = 1; return g_holding[adr]; } *g = 0; return 0;
}
uint8_t uyg_coil(uint16_t adr, int *g) {
    if (adr < 4) { *g = 1; return g_coil[adr]; } *g = 0; return 0;
}
int uyg_holding_yaz(uint16_t adr, uint16_t d) {
    if (adr < 4) { g_holding[adr] = d; return 0; } return -1;
}
int uyg_coil_yaz(uint16_t adr, uint8_t d) {
    if (adr < 4) { g_coil[adr] = d ? 1 : 0; return 0; } return -1;
}

/* ---- Test altyapısı ---- */
static int gecen = 0, kalan = 0;
#define KONTROL(ad, kosul) do { \
    if (kosul) { gecen++; } \
    else { kalan++; printf("  BASARISIZ: %s\n", ad); } \
} while (0)

/* Gövdeye CRC ekleyip toplam uzunluğu döndürür (istek kurmak için). */
static size_t crc_ile(uint8_t *b, size_t n) {
    uint16_t c = modbus_crc(b, n);
    b[n] = (uint8_t)(c & 0xFF); b[n + 1] = (uint8_t)(c >> 8);
    return n + 2;
}

int main(void)
{
    uint8_t istek[64], cevap[260];
    size_t ni, nc;

    /* 1) FC04 input oku: adr0, 2 adet -> 1234, 5678 */
    {
        uint8_t g[] = {2, 0x04, 0, 0, 0, 2};
        ni = crc_ile(memcpy(istek, g, 6), 6);
        nc = modbus_isle(istek, ni, cevap, sizeof cevap);
        KONTROL("FC04 uzunluk", nc == 3 + 4 + 2);
        KONTROL("FC04 bayt sayisi", cevap[2] == 4);
        KONTROL("FC04 deger0", ((cevap[3] << 8) | cevap[4]) == 1234);
        KONTROL("FC04 deger1", ((cevap[5] << 8) | cevap[6]) == 5678);
        KONTROL("FC04 crc", modbus_crc(cevap, nc - 2) ==
                ((uint16_t)cevap[nc-2] | (cevap[nc-1] << 8)));
    }

    /* 2) FC03 holding oku: adr0 -> 60 */
    {
        uint8_t g[] = {2, 0x03, 0, 0, 0, 1};
        ni = crc_ile(memcpy(istek, g, 6), 6);
        nc = modbus_isle(istek, ni, cevap, sizeof cevap);
        KONTROL("FC03 deger", ((cevap[3] << 8) | cevap[4]) == 60);
    }

    /* 3) FC06 holding yaz: adr0 = 85, sonra geri oku */
    {
        uint8_t g[] = {2, 0x06, 0, 0, 0, 85};
        ni = crc_ile(memcpy(istek, g, 6), 6);
        nc = modbus_isle(istek, ni, cevap, sizeof cevap);
        KONTROL("FC06 echo", nc == 8 && cevap[5] == 85);
        KONTROL("FC06 yazildi", g_holding[0] == 85);
    }

    /* 4) FC05 coil yaz (ac), sonra FC01 ile oku */
    {
        uint8_t g[] = {2, 0x05, 0, 0, 0xFF, 0x00};
        ni = crc_ile(memcpy(istek, g, 6), 6);
        nc = modbus_isle(istek, ni, cevap, sizeof cevap);
        KONTROL("FC05 echo", nc == 8 && cevap[4] == 0xFF);
        KONTROL("FC05 coil acik", g_coil[0] == 1);

        uint8_t h[] = {2, 0x01, 0, 0, 0, 1};
        ni = crc_ile(memcpy(istek, h, 6), 6);
        nc = modbus_isle(istek, ni, cevap, sizeof cevap);
        KONTROL("FC01 bit", cevap[2] == 1 && (cevap[3] & 1) == 1);
    }

    /* 5) FC16 coklu yaz: adr1'den 2 register (111, 222) */
    {
        uint8_t g[] = {2, 0x10, 0, 1, 0, 2, 4, 0, 111, 0, 222};
        ni = crc_ile(memcpy(istek, g, 11), 11);
        nc = modbus_isle(istek, ni, cevap, sizeof cevap);
        KONTROL("FC16 cevap", nc == 8 && cevap[5] == 2);
        KONTROL("FC16 yazildi", g_holding[1] == 111 && g_holding[2] == 222);
    }

    /* 6) Istisna: desteklenmeyen fonksiyon (0x07) */
    {
        uint8_t g[] = {2, 0x07, 0, 0, 0, 1};
        ni = crc_ile(memcpy(istek, g, 6), 6);
        nc = modbus_isle(istek, ni, cevap, sizeof cevap);
        KONTROL("istisna fonksiyon", nc == 5 &&
                cevap[1] == (0x07 | 0x80) && cevap[2] == 0x01);
    }

    /* 7) Istisna: yasadisi adres (input adr 10 yok) */
    {
        uint8_t g[] = {2, 0x04, 0, 10, 0, 1};
        ni = crc_ile(memcpy(istek, g, 6), 6);
        nc = modbus_isle(istek, ni, cevap, sizeof cevap);
        KONTROL("istisna adres", nc == 5 && cevap[2] == 0x02);
    }

    /* 8) Baska slave (id=5) -> cevap yok */
    {
        uint8_t g[] = {5, 0x03, 0, 0, 0, 1};
        ni = crc_ile(memcpy(istek, g, 6), 6);
        nc = modbus_isle(istek, ni, cevap, sizeof cevap);
        KONTROL("yabanci id sessiz", nc == 0);
    }

    /* 9) Bozuk CRC -> cevap yok */
    {
        uint8_t g[] = {2, 0x03, 0, 0, 0, 1};
        ni = crc_ile(memcpy(istek, g, 6), 6);
        istek[ni - 1] ^= 0xFF;            /* CRC'yi boz */
        nc = modbus_isle(istek, ni, cevap, sizeof cevap);
        KONTROL("bozuk crc sessiz", nc == 0);
    }

    /* 10) Yayin adresi (0) -> tum slave'ler yazar ama CEVAP VERMEZ */
    {
        g_holding[0] = 1;
        uint8_t g[] = {0, 0x06, 0, 0, 0, 77};
        ni = crc_ile(memcpy(istek, g, 6), 6);
        nc = modbus_isle(istek, ni, cevap, sizeof cevap);
        KONTROL("yayin cevapsiz", nc == 0);
        KONTROL("yayin yine de yazdi", g_holding[0] == 77);
    }

    printf("\n%d gecti, %d kaldi\n", gecen, kalan);
    return kalan ? 1 : 0;
}
