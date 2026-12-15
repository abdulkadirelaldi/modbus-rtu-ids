/* rastgele.h — küçük, bağımsız gürültü üreteci (sensör simülasyonu için).
 *
 * STM32'de rand() çekmek yerine minik bir xorshift kullanıyoruz: deterministik,
 * hafif, kütüphane gerektirmez. Her kart kendi kopyasını alır (static inline).
 */
#ifndef RASTGELE_H
#define RASTGELE_H

#include <stdint.h>

static uint32_t _rast_durum = 0x1234ABCDu;

static inline uint32_t rast_u32(void)
{
    uint32_t x = _rast_durum;
    x ^= x << 13; x ^= x >> 17; x ^= x << 5;
    _rast_durum = x;
    return x;
}

/* [-genlik, +genlik] arası tamsayı gürültü. */
static inline int rast_gurultu(int genlik)
{
    if (genlik <= 0) return 0;
    return (int)(rast_u32() % (uint32_t)(2 * genlik + 1)) - genlik;
}

/* Değeri [alt, ust] aralığına sıkıştır. */
static inline int sikistir(int d, int alt, int ust)
{
    if (d < alt) return alt;
    if (d > ust) return ust;
    return d;
}

#endif /* RASTGELE_H */
