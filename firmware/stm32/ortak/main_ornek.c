/* main_ornek.c — STM32CubeIDE main.c'ye eklenecek KÖPRÜ kodu (referans).
 *
 * Bu dosyayı olduğu gibi derlemeyiz; CubeIDE'nin ürettiği main.c içindeki
 * "USER CODE" bölgelerine aşağıdaki parçaları yapıştırırız. Hangi parça nereye
 * gider -> yorumlarda yazıyor. Kurulum adımları: OKU_STM32.md.
 *
 * Donanım akışı:
 *   USART1 (PA9=TX, PA10=RX) --> MAX485 (DI, RO) --> RS-485 A/B hattı
 *   PA8 (DE) --> MAX485 DE+RE (yön): YÜKSEK = gönder, DÜŞÜK = dinle
 *
 * Çalışma: boşta dinler; master bir çerçeve + 3.5 karakter sessizlik yollayınca
 * UART "IDLE" kesmesi tetiklenir, çerçeve işlenir, cevap varsa DE yükseltilip
 * gönderilir, sonra tekrar dinlemeye geçilir.
 */

/* ======================================================================
 * 1) /* USER CODE BEGIN Includes */
 * ==================================================================== */
#include "modbus_slave.h"
#include "uygulama.h"

/* ======================================================================
 * 2) /* USER CODE BEGIN PV */   (Private Variables)
 * ==================================================================== */
#define RX_BOY        256
static uint8_t  rx_tampon[RX_BOY];     /* UART'ın yazdığı ham tampon */
static uint8_t  cerceve[RX_BOY];       /* işlenecek kopyası */
static uint8_t  cevap[260];            /* giden cevap */
static volatile uint16_t cerceve_uz = 0;   /* gelen çerçeve uzunluğu */
static volatile uint8_t  cerceve_var = 0;  /* 1 = işlenecek çerçeve hazır */

/* MAX485 yön pini. CubeMX'te PA8'i GPIO_Output yap, etiketini DE485 koy.
 * (Etiket koyarsan DE485_GPIO_Port / DE485_Pin makroları üretilir.) */
#define DE_GONDER()   HAL_GPIO_WritePin(DE485_GPIO_Port, DE485_Pin, GPIO_PIN_SET)
#define DE_DINLE()    HAL_GPIO_WritePin(DE485_GPIO_Port, DE485_Pin, GPIO_PIN_RESET)

/* ======================================================================
 * 3) /* USER CODE BEGIN 0 */   (fonksiyonlar — main'den önce)
 * ==================================================================== */

/* UART boş hatta (çerçeve sonu) ya da tampon dolunca çağrılır. */
void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *huart, uint16_t Size)
{
    if (huart->Instance == USART1) {
        if (!cerceve_var && Size > 0 && Size <= RX_BOY) {
            for (uint16_t i = 0; i < Size; i++) cerceve[i] = rx_tampon[i];
            cerceve_uz = Size;
            cerceve_var = 1;             /* ana döngü işleyecek */
        }
        /* Dinlemeyi yeniden başlat (sonraki çerçeve için). */
        HAL_UARTEx_ReceiveToIdle_IT(&huart1, rx_tampon, RX_BOY);
    }
}

/* ÖNEMLİ: parite/çerçeve/gürültü hatasında HAL alımı DURDURUR. Burada yeniden
 * başlatmazsak kart ilk bozuk bayttan sonra sağırlaşır (açılış paraziti,
 * saldırganın çakıştırdığı çerçeveler). */
void HAL_UART_ErrorCallback(UART_HandleTypeDef *huart)
{
    if (huart->Instance == USART1) {
        HAL_UARTEx_ReceiveToIdle_IT(&huart1, rx_tampon, RX_BOY);
    }
}

/* ======================================================================
 * 4) /* USER CODE BEGIN 2 */   (main içinde, while'dan ÖNCE — kurulum)
 * ==================================================================== */
    /*
    DE_DINLE();                      // açılışta dinleme modunda
    uyg_baslat();                    // register ilk değerleri
    HAL_UARTEx_ReceiveToIdle_IT(&huart1, rx_tampon, RX_BOY);
    uint32_t son_fizik = HAL_GetTick();
    */

/* ======================================================================
 * 5) /* USER CODE BEGIN 3 */   (while(1) döngüsünün İÇİ)
 * ==================================================================== */
    /*
    // --- gelen çerçeve var mı? ---
    if (cerceve_var) {
        size_t nc = modbus_isle(cerceve, cerceve_uz, cevap, sizeof cevap);
        cerceve_var = 0;             // tamponu serbest bırak
        if (nc > 0) {
            HAL_UART_AbortReceive(&huart1);               // kendi yankımızı okumayalım
            DE_GONDER();                                  // sürücüyü aç
            HAL_UART_Transmit(&huart1, cevap, nc, 100);   // TC'yi bekler
            DE_DINLE();                                   // tekrar dinle
            HAL_UARTEx_ReceiveToIdle_IT(&huart1, rx_tampon, RX_BOY);
        }
    }

    // --- fiziği ~100 ms'de bir ilerlet ---
    uint32_t simdi = HAL_GetTick();
    if (simdi - son_fizik >= 100) {
        uyg_guncelle(simdi - son_fizik);
        son_fizik = simdi;
    }
    */
