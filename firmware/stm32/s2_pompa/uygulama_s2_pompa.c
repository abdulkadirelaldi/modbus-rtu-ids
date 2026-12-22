/* uygulama_s2_pompa.c — S2: Pompa slave'i (NUCLEO-F401RE, adres 2).
 *
 * Register haritası (ortak/harita.py ile birebir):
 *   Input (FC04): IR0 = akım x100 (A)
 *   Holding (FC03/06): HR0 = hız (% 0..100) — master yazar
 *   Coil (FC01/05): coil0 = pompa aç/kapat — master yazar
 *
 * Fizik: pompa KAPALI ise akım ~0.05 A (kaçak). AÇIK ise akım hıza bağlı:
 * ~0.30 A boşta + hız% kadar 2.70 A'e dek + gürültü. Akım x100 saklanır.
 */
#include "uygulama.h"
#include "rastgele.h"

#define ID        2

static int akim_x100;     /* IR0 */
static int hiz;           /* HR0 (0..100) */
static int pompa_acik;    /* coil0 */

uint8_t uyg_slave_id(void) { return ID; }

void uyg_baslat(void)
{
    hiz = 60;
    pompa_acik = 0;
    akim_x100 = 5;        /* 0.05 A */
}

void uyg_guncelle(uint32_t ms)
{
    (void)ms;
    int hedef;
    if (pompa_acik)
        hedef = 30 + (270 * hiz) / 100;   /* 0.30..3.00 A -> x100 */
    else
        hedef = 5;                        /* 0.05 A kaçak */
    akim_x100 += (hedef - akim_x100) / 4 + rast_gurultu(2);
    akim_x100 = sikistir(akim_x100, 0, 350);
}

uint16_t uyg_input_reg(uint16_t adr, int *gecerli)
{
    if (adr == 0) { *gecerli = 1; return (uint16_t)akim_x100; }
    *gecerli = 0;
    return 0;
}

uint16_t uyg_holding(uint16_t adr, int *gecerli)
{
    if (adr == 0) { *gecerli = 1; return (uint16_t)hiz; }
    *gecerli = 0;
    return 0;
}

uint8_t uyg_coil(uint16_t adr, int *gecerli)
{
    if (adr == 0) { *gecerli = 1; return (uint8_t)(pompa_acik ? 1 : 0); }
    *gecerli = 0;
    return 0;
}

int uyg_holding_yaz(uint16_t adr, uint16_t deger)
{
    if (adr == 0) { hiz = sikistir((int)deger, 0, 100); return 0; }
    return -1;
}

int uyg_coil_yaz(uint16_t adr, uint8_t deger)
{
    if (adr == 0) { pompa_acik = deger ? 1 : 0; return 0; }
    return -1;
}

/* İkinci kanal: pompa durumu (dijital). Açıksa 1000, kapalıysa 0.
 * akış ESP32'si bu pini dijital okur; pompa kapalı görünürken akış varsa saldırı. */
int uyg_kanal2(void) { return pompa_acik ? 1000 : 0; }
