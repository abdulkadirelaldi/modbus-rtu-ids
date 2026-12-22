/* uygulama_s3_tank.c — S3: Tank seviye slave'i (NUCLEO-L152RE, adres 3).
 *
 * Register haritası (ortak/harita.py ile birebir):
 *   Input (FC04): IR0 = seviye x10 (%)
 *   Holding (FC03/06): HR0 = eşik x10 (%) — master yazar
 *   Coil: yok
 *
 * Fizik: seviye 20–80% arasında yavaş gidip gelen (üçgen) bir dalga + gürültü.
 * Master seviyeyi okuyup pompayı (S2) yönetir; bu da gerçekçi Modbus trafiği
 * üretir. Pompa-tank fiziksel bağı Faz 2'de GPIO ile eklenebilir (şimdilik
 * her kart bağımsız simüle eder — bilerek sade tutuldu).
 */
#include "uygulama.h"
#include "rastgele.h"

#define ID        3

static int seviye_x10;    /* IR0 */
static int esik_x10;      /* HR0 */
static int yon;           /* +1 dolar, -1 boşalır */

uint8_t uyg_slave_id(void) { return ID; }

void uyg_baslat(void)
{
    seviye_x10 = 500;     /* 50.0% */
    esik_x10 = 300;       /* 30.0% eşik */
    yon = +1;
}

void uyg_guncelle(uint32_t ms)
{
    (void)ms;
    seviye_x10 += yon * 4 + rast_gurultu(2);
    if (seviye_x10 >= 800) yon = -1;      /* üstte dönülür */
    if (seviye_x10 <= 200) yon = +1;      /* altta dönülür */
    seviye_x10 = sikistir(seviye_x10, 0, 1000);
}

uint16_t uyg_input_reg(uint16_t adr, int *gecerli)
{
    if (adr == 0) { *gecerli = 1; return (uint16_t)seviye_x10; }
    *gecerli = 0;
    return 0;
}

uint16_t uyg_holding(uint16_t adr, int *gecerli)
{
    if (adr == 0) { *gecerli = 1; return (uint16_t)esik_x10; }
    *gecerli = 0;
    return 0;
}

uint8_t uyg_coil(uint16_t adr, int *gecerli)
{
    (void)adr;
    *gecerli = 0;
    return 0;
}

int uyg_holding_yaz(uint16_t adr, uint16_t deger)
{
    if (adr == 0) { esik_x10 = (int)deger; return 0; }
    return -1;
}

int uyg_coil_yaz(uint16_t adr, uint8_t deger)
{
    (void)adr; (void)deger;
    return -1;
}

/* İkinci kanal: tank seviyesi 0..1000 (=0..100%). main_kart DAC ile analog
 * voltaja çevirir; seviye ESP32'si analogRead ile okur. Kablolu (Modbus) ile
 * kablosuz seviye büyük farkla ayrışırsa saldırı. */
int uyg_kanal2(void) { return seviye_x10; }
