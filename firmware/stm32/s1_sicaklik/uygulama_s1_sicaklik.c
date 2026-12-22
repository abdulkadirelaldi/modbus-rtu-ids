/* uygulama_s1_sicaklik.c — S1: Sıcaklık/Nem slave'i (NUCLEO-G071RB, adres 1).
 *
 * Register haritası (ortak/harita.py ile birebir):
 *   Input (FC04): IR0 = sıcaklık x10 (°C),  IR1 = nem x10 (%)
 *   Holding (FC03/06): HR0 = alarm eşiği x10 (°C) — master yazar, biz saklarız
 *   Coil: yok
 *
 * Fizik: sıcaklık 25°C, nem %50 çevresinde yavaş rastgele yürüyüş + gürültü.
 * Not: slave'ler birbirinden habersiz, bağımsız simüle eder (tasarım tercihi).
 */
#include "uygulama.h"
#include "rastgele.h"

#define ID            1
#define HEDEF_SIC     250     /* 25.0°C x10 */
#define HEDEF_NEM     500     /* 50.0%  x10 */

static int sicaklik_x10;      /* IR0 */
static int nem_x10;           /* IR1 */
static int alarm_esik_x10;    /* HR0 */

uint8_t uyg_slave_id(void) { return ID; }

void uyg_baslat(void)
{
    sicaklik_x10 = HEDEF_SIC;
    nem_x10 = HEDEF_NEM;
    alarm_esik_x10 = 300;     /* 30.0°C varsayılan eşik */
}

void uyg_guncelle(uint32_t ms)
{
    (void)ms;
    /* Hedefe doğru çek + küçük gürültü (yavaş sürüklenme). */
    sicaklik_x10 += (HEDEF_SIC - sicaklik_x10) / 20 + rast_gurultu(3);
    nem_x10      += (HEDEF_NEM - nem_x10) / 20 + rast_gurultu(5);
    sicaklik_x10 = sikistir(sicaklik_x10, 150, 450);   /* 15–45°C */
    nem_x10      = sikistir(nem_x10, 200, 900);        /* 20–90%  */
}

uint16_t uyg_input_reg(uint16_t adr, int *gecerli)
{
    *gecerli = 1;
    if (adr == 0) return (uint16_t)sicaklik_x10;
    if (adr == 1) return (uint16_t)nem_x10;
    *gecerli = 0;
    return 0;
}

uint16_t uyg_holding(uint16_t adr, int *gecerli)
{
    if (adr == 0) { *gecerli = 1; return (uint16_t)alarm_esik_x10; }
    *gecerli = 0;
    return 0;
}

uint8_t uyg_coil(uint16_t adr, int *gecerli)
{
    (void)adr;
    *gecerli = 0;             /* bu kartta coil yok */
    return 0;
}

int uyg_holding_yaz(uint16_t adr, uint16_t deger)
{
    if (adr == 0) { alarm_esik_x10 = (int)deger; return 0; }
    return -1;
}

int uyg_coil_yaz(uint16_t adr, uint8_t deger)
{
    (void)adr; (void)deger;
    return -1;                /* coil yok */
}

/* S1'de ikinci (kablosuz) kanal yok. */
int uyg_kanal2(void) { return -1; }
