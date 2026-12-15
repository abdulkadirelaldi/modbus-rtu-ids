/* goz_ornek.c — Elektriksel göz (STM32F407G-DISC1) köprü kodu (referans).
 *
 * RS-485 A/B tellerinin voltajını ÇİFT EŞZAMANLI ADC ile örnekler; iletim anında
 * yüksek hızlı bir pencere yakalayıp USB CDC ile Pi'ye gönderir. Amaç: "kim
 * iletti" sorusunu elektriksel parmak izinden yanıtlamak (bayttan fiziğe).
 *
 * Donanım:
 *   PA1 = tel A (ADC1_IN1),  PA2 = tel B (ADC2_IN2)   [10k/15k bölücü ile]
 *   ADC1 master + ADC2 slave, "Regular simultaneous" çift mod
 *   TIM2 TRGO tetikler (Fs ~1.0-1.5 MHz/tel), DMA döngüsel çift tampon
 *   USB_OTG_FS = CDC (sanal COM, micro-B) -> Pi
 *
 * Paket biçimi gateway/goz.py ile BİREBİR aynı (küçük-endian):
 *   [A5 5A][seq u16][t_us u32][n u16][durum u8][rez u8][A u16×n][B u16×n][crc16]
 *
 * Bu dosya CubeIDE main.c "USER CODE" bölgelerine yapıştırılır. Kurulum: OKU_GOZ.md
 */

/* ===== USER CODE BEGIN Includes ===== */
#include "usbd_cdc_if.h"
#include <string.h>

/* ===== USER CODE BEGIN PV ===== */
#define BLOK      512            /* yarım tampondaki örnek sayısı (A=B=BLOK) */
#define ESIK      150            /* diferansiyel salınım bu ADC adımını aşarsa: iletim */

static uint32_t adc_tampon[BLOK * 2];   /* çift tampon: her söz = (ADC2<<16)|ADC1 */
static uint8_t  paket[12 + 4 * BLOK + 2];
static uint16_t seq = 0;

extern ADC_HandleTypeDef hadc1;
extern TIM_HandleTypeDef htim2;

/* ===== USER CODE BEGIN 0 ===== */

/* Modbus CRC-16 (gateway/goz.py ile aynı) */
static uint16_t crc16(const uint8_t *b, uint32_t n) {
    uint16_t c = 0xFFFF;
    for (uint32_t i = 0; i < n; i++) {
        c ^= b[i];
        for (int j = 0; j < 8; j++) c = (c & 1) ? (c >> 1) ^ 0xA001 : (c >> 1);
    }
    return c;
}

/* Yarım tamponu paketleyip (iletim varsa) USB ile gönder. */
static void blok_isle(uint32_t *yarim) {
    /* diferansiyeli tara: aktif mi? */
    int enk = 100000, enb = -100000;
    for (int i = 0; i < BLOK; i++) {
        int a = yarim[i] & 0xFFFF, b = (yarim[i] >> 16) & 0xFFFF;
        int d = a - b;
        if (d < enk) enk = d;
        if (d > enb) enb = d;
    }
    uint8_t durum = (enb - enk) > ESIK ? 1 : 0;
    if (!durum) return;                 /* boş hat: bant genişliği harcama */

    uint32_t t_us = __HAL_TIM_GET_COUNTER(&htim2);   /* kaba zaman damgası */
    uint8_t *p = paket;
    p[0] = 0xA5; p[1] = 0x5A;
    *(uint16_t *)(p + 2) = seq++;
    *(uint32_t *)(p + 4) = t_us;
    *(uint16_t *)(p + 8) = BLOK;
    p[10] = durum; p[11] = 0;
    uint16_t *A = (uint16_t *)(p + 12);
    uint16_t *B = (uint16_t *)(p + 12 + 2 * BLOK);
    for (int i = 0; i < BLOK; i++) {
        A[i] = yarim[i] & 0xFFFF;
        B[i] = (yarim[i] >> 16) & 0xFFFF;
    }
    uint32_t gov = 12 + 4 * BLOK;
    uint16_t c = crc16(p, gov);
    p[gov] = c & 0xFF; p[gov + 1] = c >> 8;

    /* USB meşgulse paketi düşür (gerçek zamanı bozma). APP_TX_DATA_SIZE >= paket! */
    CDC_Transmit_FS(paket, gov + 2);
}

/* DMA ilk yarıyı doldurdu */
void HAL_ADC_ConvHalfCpltCallback(ADC_HandleTypeDef *h) {
    if (h->Instance == ADC1) blok_isle(&adc_tampon[0]);
}
/* DMA ikinci yarıyı doldurdu */
void HAL_ADC_ConvCpltCallback(ADC_HandleTypeDef *h) {
    if (h->Instance == ADC1) blok_isle(&adc_tampon[BLOK]);
}

/* ===== USER CODE BEGIN 2 ===== (main içinde, while'dan önce) */
    /*
    HAL_TIM_Base_Start(&htim2);                    // ADC tetikleyici
    HAL_ADCEx_MultiModeStart_DMA(&hadc1, adc_tampon, BLOK * 2);
    */

/* ===== USER CODE BEGIN 3 ===== (while(1) içi) */
    /*
    // İş kesmelerde yapılıyor; ana döngü boş kalabilir.
    HAL_Delay(10);
    */
