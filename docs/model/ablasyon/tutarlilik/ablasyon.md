# Dört-kanıt ablasyonu — göz: tutarlilik, eğitim cihazı: pi4 — SENTETİK veri (sanal hat)

Gece bazlı ayrım: G1+G2 eğitim, G3 test. Elektriksel (K4) ve kablosuz (K3'ün bir kısmı) kanıtlar model/kanit.py'deki açık varsayımlarla simüle edildi; gerçek donanım sonuçları ayrı tabloda verilecek.
Tekrar: 5 seed, ortalama ± std. Δ = tam füzyona göre Makro-F1 farkı.

## Test A — aynı saldırgan cihaz (G3)

| Yapı | İkili F1 | Makro-F1 (15 sınıf) | Sahte-cevap ailesi F1 | Yanlış alarm | Δ Makro-F1 |
|---|---|---|---|---|---|
| Tam füzyon (K1+K2+K3+K4) | 0.969 ± 0.005 | 0.612 ± 0.037 | 0.297 ± 0.058 | 0.081 ± 0.035 | — |
| − K1 içerik | 0.936 ± 0.008 | 0.519 ± 0.054 | 0.328 ± 0.062 | 0.329 ± 0.135 | -0.093 |
| − K2 zamanlama | 0.963 ± 0.010 | 0.533 ± 0.011 | 0.197 ± 0.051 | 0.152 ± 0.046 | -0.078 |
| − K3 süreç fiziği | 0.934 ± 0.019 | 0.557 ± 0.030 | 0.244 ± 0.056 | 0.334 ± 0.091 | -0.054 |
| − K4 elektriksel | 0.980 ± 0.007 | 0.655 ± 0.022 | 0.293 ± 0.041 | 0.066 ± 0.009 | +0.044 |
| Yalnız protokol (K1+K2) | 0.943 ± 0.013 | 0.639 ± 0.042 | 0.337 ± 0.079 | 0.392 ± 0.161 | +0.028 |

## Test B — eğitimde görülmemiş saldırgan cihaz (G3)

| Yapı | İkili F1 | Makro-F1 (15 sınıf) | Sahte-cevap ailesi F1 | Yanlış alarm | Δ Makro-F1 |
|---|---|---|---|---|---|
| Tam füzyon (K1+K2+K3+K4) | 0.940 ± 0.022 | 0.332 ± 0.030 | 0.095 ± 0.030 | 0.106 ± 0.057 | — |
| − K1 içerik | 0.891 ± 0.011 | 0.168 ± 0.042 | 0.033 ± 0.044 | 0.805 ± 0.097 | -0.165 |
| − K2 zamanlama | 0.937 ± 0.011 | 0.327 ± 0.044 | 0.065 ± 0.040 | 0.157 ± 0.097 | -0.005 |
| − K3 süreç fiziği | 0.884 ± 0.027 | 0.296 ± 0.034 | 0.050 ± 0.023 | 0.425 ± 0.162 | -0.036 |
| − K4 elektriksel | 0.980 ± 0.007 | 0.655 ± 0.022 | 0.293 ± 0.041 | 0.066 ± 0.009 | +0.323 |
| Yalnız protokol (K1+K2) | 0.943 ± 0.013 | 0.639 ± 0.042 | 0.337 ± 0.079 | 0.392 ± 0.161 | +0.307 |
