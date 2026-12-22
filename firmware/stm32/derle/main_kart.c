/* main_kart.c — CubeIDE'siz, doğrudan derlenen slave main'i (3 kart ortak).
 *
 * Kart ailesi derleme bayrağıyla seçilir (Makefile verir):
 *   -DSTM32G071xx  -> NUCLEO-G071RB (S1 sıcaklık)
 *   -DSTM32F401xE  -> NUCLEO-F401RE (S2 pompa)
 *   -DSTM32L152xE  -> NUCLEO-L152RE (S3 tank)
 *
 * İçerik, ortak/main_ornek.c'deki köprünün aynısı + CubeMX'in normalde
 * ürettiği kurulum (saat, GPIO, USART1, kesmeler). Pinler üç kartta aynı:
 *   PA9  = USART1_TX -> MAX485 DI   (Arduino başlığı D8)
 *   PA10 = USART1_RX <- MAX485 RO   (D2)
 *   PA8  = DE+RE (yön)              (D7)
 *   PA5  = yeşil kullanıcı LED'i    (D13) — çerçeve gelince yanıp söner
 * Hat: 19200 baud, 8 veri + çift parite + 1 stop (8E1).
 */
#if defined(STM32G071xx)
  #include "stm32g0xx_hal.h"
  #define USART_AF  GPIO_AF1_USART1
#elif defined(STM32F401xE)
  #include "stm32f4xx_hal.h"
  #define USART_AF  GPIO_AF7_USART1
#elif defined(STM32L152xE)
  #include "stm32l1xx_hal.h"
  #define USART_AF  GPIO_AF7_USART1
#else
  #error "Kart ailesi tanimli degil (Makefile KART=s1|s2|s3)"
#endif

#include "modbus_slave.h"
#include "uygulama.h"

#define DE_PORT   GPIOA
#define DE_PIN    GPIO_PIN_8
#define LED_PORT  GPIOA
#define LED_PIN   GPIO_PIN_5

#define DE_GONDER()  HAL_GPIO_WritePin(DE_PORT, DE_PIN, GPIO_PIN_SET)
#define DE_DINLE()   HAL_GPIO_WritePin(DE_PORT, DE_PIN, GPIO_PIN_RESET)

/* ---- İkinci fiziksel kanal (kablosuz ESP32'ye) ----
 * F401 (pompa): dijital çıkış PA6 (Arduino D12). ESP32 digitalRead.
 * L152 (tank) : DAC_OUT1 = PA4 analog voltaj. ESP32 analogRead. HAL DAC modülü
 *               derlemede yok; saf register ile sürülür. */
#if defined(STM32F401xE)
  #define KANAL2_DIJITAL 1
  #define K2_PORT  GPIOA
  #define K2_PIN   GPIO_PIN_6
#elif defined(STM32L152xE)
  #define KANAL2_DAC 1
#endif

UART_HandleTypeDef huart1;

#define RX_BOY 256
static uint8_t  rx_tampon[RX_BOY];
static uint8_t  cerceve[RX_BOY];
static uint8_t  cevap[260];
static volatile uint16_t cerceve_uz = 0;
static volatile uint8_t  cerceve_var = 0;
static volatile uint32_t hata_sayisi = 0;   /* parite/çerçeve hatası (debugger'da izlenir) */

static void hata_dongusu(void)
{
    /* Kurulum başarısız: LED hızlı yanıp söner. */
    for (;;) { HAL_GPIO_TogglePin(LED_PORT, LED_PIN); for (volatile int i = 0; i < 200000; i++); }
}

/* ------------------------------------------------------------------ saat */
/* Hepsi dahili HSI 16 MHz ile çalışır: kristal/ST-LINK MCO'ya bağımlılık yok.
 * 19200 baud için 16 MHz'te bölen hatası < %0,1. */
static void saat_kur(void)
{
#if defined(STM32L152xE)
    /* L1 açılışta MSI 2 MHz ile başlar -> HSI 16 MHz'e geç. */
    RCC_OscInitTypeDef osc = {0};
    RCC_ClkInitTypeDef clk = {0};
    __HAL_RCC_PWR_CLK_ENABLE();
    __HAL_PWR_VOLTAGESCALING_CONFIG(PWR_REGULATOR_VOLTAGE_SCALE1);
    osc.OscillatorType = RCC_OSCILLATORTYPE_HSI;
    osc.HSIState = RCC_HSI_ON;
    osc.HSICalibrationValue = RCC_HSICALIBRATION_DEFAULT;
    osc.PLL.PLLState = RCC_PLL_NONE;
    if (HAL_RCC_OscConfig(&osc) != HAL_OK) hata_dongusu();
    clk.ClockType = RCC_CLOCKTYPE_HCLK | RCC_CLOCKTYPE_SYSCLK |
                    RCC_CLOCKTYPE_PCLK1 | RCC_CLOCKTYPE_PCLK2;
    clk.SYSCLKSource = RCC_SYSCLKSOURCE_HSI;
    clk.AHBCLKDivider = RCC_SYSCLK_DIV1;
    clk.APB1CLKDivider = RCC_HCLK_DIV1;
    clk.APB2CLKDivider = RCC_HCLK_DIV1;
    if (HAL_RCC_ClockConfig(&clk, FLASH_LATENCY_1) != HAL_OK) hata_dongusu();
#else
    /* G0 ve F4 zaten HSI 16 MHz ile açılır; değiştirilecek bir şey yok. */
    SystemCoreClockUpdate();
#endif
}

/* ------------------------------------------------------------------ GPIO */
static void gpio_kur(void)
{
    GPIO_InitTypeDef g = {0};
    __HAL_RCC_GPIOA_CLK_ENABLE();

    HAL_GPIO_WritePin(DE_PORT, DE_PIN, GPIO_PIN_RESET);   /* açılışta DİNLE */
    HAL_GPIO_WritePin(LED_PORT, LED_PIN, GPIO_PIN_RESET);

    g.Pin = DE_PIN | LED_PIN;
    g.Mode = GPIO_MODE_OUTPUT_PP;
    g.Pull = GPIO_NOPULL;
    g.Speed = GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(GPIOA, &g);
}

/* İkinci kanal çıkışını kur (karta göre dijital GPIO ya da DAC). */
static void kanal2_kur(void)
{
#if defined(KANAL2_DIJITAL)
    GPIO_InitTypeDef g = {0};
    HAL_GPIO_WritePin(K2_PORT, K2_PIN, GPIO_PIN_RESET);
    g.Pin = K2_PIN;
    g.Mode = GPIO_MODE_OUTPUT_PP;
    g.Pull = GPIO_NOPULL;
    g.Speed = GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(K2_PORT, &g);
#elif defined(KANAL2_DAC)
    GPIO_InitTypeDef g = {0};
    g.Pin = GPIO_PIN_4;                 /* PA4 = DAC_OUT1, analog */
    g.Mode = GPIO_MODE_ANALOG;
    g.Pull = GPIO_NOPULL;
    HAL_GPIO_Init(GPIOA, &g);
    RCC->APB1ENR |= RCC_APB1ENR_DACEN;  /* DAC saati */
    DAC->CR = DAC_CR_EN1;               /* kanal1 aç, çıkış tamponu açık (BOFF1=0) */
#endif
}

/* 0..1000 ölçekli süreç değerini ikinci kanala yaz; -1 = kanal yok. */
static void kanal2_yaz(int deger)
{
    if (deger < 0) return;
#if defined(KANAL2_DIJITAL)
    HAL_GPIO_WritePin(K2_PORT, K2_PIN, deger > 0 ? GPIO_PIN_SET : GPIO_PIN_RESET);
#elif defined(KANAL2_DAC)
    if (deger > 1000) deger = 1000;
    DAC->DHR12R1 = (uint32_t)deger * 4095u / 1000u;   /* 12-bit sağa dayalı */
#else
    (void)deger;
#endif
}

/* HAL_UART_Init bunu çağırır (CubeMX'te stm32xx_hal_msp.c'deki karşılığı). */
void HAL_UART_MspInit(UART_HandleTypeDef *h)
{
    if (h->Instance != USART1) return;
    GPIO_InitTypeDef g = {0};
    __HAL_RCC_USART1_CLK_ENABLE();
    __HAL_RCC_GPIOA_CLK_ENABLE();

    g.Pin = GPIO_PIN_9 | GPIO_PIN_10;
    g.Mode = GPIO_MODE_AF_PP;
    /* Pull-up: gönderirken MAX485'in RE'si kapanır ve RO boşta kalır;
     * pull-up olmazsa RX pini boşta salınıp sahte bayt/parite hatası üretir. */
#ifdef RX_HARICI_PULLUP
    /* RO 5V verir. ST: VDD+0,3 V üstündeki FT bacakta dahili pull-up/down KAPALI
     * olmalı. Boşta kalmayı önleyen direnç dışarıda: RO -> 10k -> MAX485'in 5V'u. */
    g.Pull = GPIO_NOPULL;
#else
    g.Pull = GPIO_PULLUP;
#endif
    g.Speed = GPIO_SPEED_FREQ_HIGH;
    g.Alternate = USART_AF;
    HAL_GPIO_Init(GPIOA, &g);

    HAL_NVIC_SetPriority(USART1_IRQn, 0, 0);
    HAL_NVIC_EnableIRQ(USART1_IRQn);
}

static void usart1_kur(void)
{
    huart1.Instance = USART1;
    huart1.Init.BaudRate = 19200;
    huart1.Init.WordLength = UART_WORDLENGTH_9B;   /* 8 veri + 1 parite */
    huart1.Init.StopBits = UART_STOPBITS_1;
    huart1.Init.Parity = UART_PARITY_EVEN;
    huart1.Init.Mode = UART_MODE_TX_RX;
    huart1.Init.HwFlowCtl = UART_HWCONTROL_NONE;
    huart1.Init.OverSampling = UART_OVERSAMPLING_16;
    if (HAL_UART_Init(&huart1) != HAL_OK) hata_dongusu();
}

static void dinlemeyi_baslat(void)
{
    HAL_UARTEx_ReceiveToIdle_IT(&huart1, rx_tampon, RX_BOY);
}

/* ------------------------------------------------------------- kesmeler */
void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *h, uint16_t Size)
{
    if (h->Instance != USART1) return;
    if (!cerceve_var && Size > 0 && Size <= RX_BOY) {
        for (uint16_t i = 0; i < Size; i++) cerceve[i] = rx_tampon[i];
        cerceve_uz = Size;
        cerceve_var = 1;
    }
    dinlemeyi_baslat();
}

/* Parite/çerçeve/gürültü/taşma hatasında HAL alımı DURDURUR. Yeniden
 * başlatmazsak kart sessizce sağırlaşır (çakışma saldırısından sonra tipik). */
void HAL_UART_ErrorCallback(UART_HandleTypeDef *h)
{
    if (h->Instance != USART1) return;
    hata_sayisi++;
    dinlemeyi_baslat();
}

void USART1_IRQHandler(void) { HAL_UART_IRQHandler(&huart1); }
void SysTick_Handler(void)   { HAL_IncTick(); }
void NMI_Handler(void)       { }
void HardFault_Handler(void) { hata_dongusu(); }

/* ------------------------------------------------------------------ ana */
int main(void)
{
    HAL_Init();
    saat_kur();
    gpio_kur();
    kanal2_kur();
    usart1_kur();

    DE_DINLE();
    uyg_baslat();
    dinlemeyi_baslat();

    uint32_t son_fizik = HAL_GetTick();
    uint32_t led_kapat = 0;

    for (;;) {
        if (cerceve_var) {
            size_t nc = modbus_isle(cerceve, cerceve_uz, cevap, sizeof cevap);
            cerceve_var = 0;
            HAL_GPIO_WritePin(LED_PORT, LED_PIN, GPIO_PIN_SET);
            led_kapat = HAL_GetTick() + 30;
            if (nc > 0) {
                /* Alımı durdur: kendi gönderdiğimizi yankı olarak okumayalım. */
                HAL_UART_AbortReceive(&huart1);
                DE_GONDER();
                HAL_UART_Transmit(&huart1, cevap, (uint16_t)nc, 100);  /* TC bekler */
                DE_DINLE();
                dinlemeyi_baslat();
            }
        }

        uint32_t simdi = HAL_GetTick();
        if (led_kapat && (int32_t)(simdi - led_kapat) >= 0) {
            HAL_GPIO_WritePin(LED_PORT, LED_PIN, GPIO_PIN_RESET);
            led_kapat = 0;
        }
        if (simdi - son_fizik >= 100) {
            uyg_guncelle(simdi - son_fizik);
            kanal2_yaz(uyg_kanal2());      /* süreci ikinci fiziksel kanala yansıt */
            son_fizik = simdi;
        }
    }
}
