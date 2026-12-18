/* libc_yok.c — Homebrew arm-none-eabi-gcc newlib içermez. Startup dosyasının
 * çağırdığı __libc_init_array ve derleyicinin kendiliğinden üretebildiği
 * mem* fonksiyonlarının en sade hâlleri. (CubeIDE'nin derleyicisinde newlib
 * vardır; orada bu dosya gerekmez.) */
#include <stddef.h>

void __libc_init_array(void) { }

void *memset(void *d, int c, size_t n)
{ unsigned char *p = d; while (n--) *p++ = (unsigned char)c; return d; }

void *memcpy(void *d, const void *s, size_t n)
{ unsigned char *a = d; const unsigned char *b = s; while (n--) *a++ = *b++; return d; }

void *memmove(void *d, const void *s, size_t n)
{
    unsigned char *a = d; const unsigned char *b = s;
    if (a < b) while (n--) *a++ = *b++;
    else { a += n; b += n; while (n--) *--a = *--b; }
    return d;
}

int memcmp(const void *x, const void *y, size_t n)
{
    const unsigned char *a = x, *b = y;
    for (; n--; a++, b++) if (*a != *b) return *a - *b;
    return 0;
}
