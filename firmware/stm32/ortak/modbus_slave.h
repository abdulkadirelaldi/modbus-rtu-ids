/* modbus_slave.h — Modbus RTU slave protokol motoru (donanımdan bağımsız).
 *
 * Bu dosya CRC, çerçeve çözme ve cevap üretmeyi bilir; UART/pin bilmez.
 * Üç slave kartında da AYNI kullanılır. Kartın farklı olan tek yanı
 * register haritası + fizik -> onu "uygulama.h" sağlar.
 *
 * Akış:  gelen ham istek --> modbus_isle() --> giden ham cevap
 *
 * Python tarafındaki ortak/modbus_rtu.py ve ortak/cozucu.py ile aynı kuralı
 * uygular: çerçeve = [adres][fonksiyon][veri...][CRC düşük][CRC yüksek],
 * CRC-16/MODBUS (polinom 0xA001, başlangıç 0xFFFF).
 */
#ifndef MODBUS_SLAVE_H
#define MODBUS_SLAVE_H

#include <stdint.h>
#include <stddef.h>

/* CRC-16/MODBUS. Çerçevedeki sıra: önce DÜŞÜK bayt (crc & 0xFF), sonra yüksek. */
uint16_t modbus_crc(const uint8_t *veri, size_t n);

/* Gelen isteği işler.
 *   istek, n      : hattan gelen ham çerçeve (CRC dahil)
 *   cevap, cevap_max : cevabın yazılacağı tampon ve boyu
 * Döner: cevap uzunluğu (bayt). 0 = cevap yok
 *        (bize ait değil, CRC bozuk, yayın adresi, ya da çerçeve kısa).
 */
size_t modbus_isle(const uint8_t *istek, size_t n,
                   uint8_t *cevap, size_t cevap_max);

#endif /* MODBUS_SLAVE_H */
