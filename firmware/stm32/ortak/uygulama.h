/* uygulama.h — her slave kartının DOLDURDUĞU arayüz.
 *
 * modbus_slave.c bu fonksiyonları çağırır ama içini bilmez. Böylece protokol
 * motoru tek; S1 sıcaklık, S2 pompa, S3 tank yalnızca bu dosyanın .c karşılığını
 * (uygulama_s1_sicaklik.c / _s2_pompa.c / _s3_tank.c) değiştirir.
 *
 * "gecerli" çıkış parametresi: adres o kartta yoksa 0 yazılır -> motor
 * Modbus "yasadışı veri adresi" (kod 0x02) istisnası döner.
 */
#ifndef UYGULAMA_H
#define UYGULAMA_H

#include <stdint.h>

/* Bu kartın Modbus slave adresi (1=S1, 2=S2, 3=S3). */
uint8_t uyg_slave_id(void);

/* Açılışta bir kez: register'lara ilk değerleri koy. */
void uyg_baslat(void);

/* Fiziği ilerlet. Ana döngüden periyodik çağrılır (ms = geçen süre). */
void uyg_guncelle(uint32_t ms);

/* Okuma. gecerli: adres varsa 1, yoksa 0. */
uint16_t uyg_input_reg(uint16_t adr, int *gecerli);   /* FC04 */
uint16_t uyg_holding(uint16_t adr, int *gecerli);     /* FC03 */
uint8_t  uyg_coil(uint16_t adr, int *gecerli);        /* FC01 (0/1) */

/* Yazma. Döner: 0 = tamam, -1 = adres yok (istisna 0x02). */
int uyg_holding_yaz(uint16_t adr, uint16_t deger);    /* FC06 / FC16 */
int uyg_coil_yaz(uint16_t adr, uint8_t deger);        /* FC05 */

/* İkinci fiziksel kanal (kablosuz ESP32'ye): kartın simüle ettiği süreç
 * değeri, 0..1000 ölçekli; -1 = bu kartta ikinci kanal yok.
 *   S2 pompa: pompa açıksa 1000, kapalıysa 0 -> dijital GPIO sürülür (akış ESP32).
 *   S3 tank : seviye 0..1000 (=0..100%) -> DAC ile analog voltaja çevrilir (seviye ESP32).
 * Sensör yerine slave'in simüle ettiği süreç, ikinci fiziksel kanaldan okunur. */
int uyg_kanal2(void);

#endif /* UYGULAMA_H */
