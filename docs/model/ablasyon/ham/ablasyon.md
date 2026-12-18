# Dört-kanıt ablasyonu — göz: ham, eğitim cihazı: pi4 — SENTETİK veri (sanal hat)

Gece bazlı ayrım: G1+G2 eğitim, G3 test. Elektriksel (K4) ve kablosuz (K3'ün bir kısmı) kanıtlar model/kanit.py'deki açık varsayımlarla simüle edildi; gerçek donanım sonuçları ayrı tabloda verilecek.
Tekrar: 3 seed, ortalama ± std. Δ = tam füzyona göre Makro-F1 farkı.

## Test A — aynı saldırgan cihaz (G3)

| Yapı | İkili F1 | Makro-F1 (15 sınıf) | Sahte-cevap ailesi F1 | Yanlış alarm | Δ Makro-F1 |
|---|---|---|---|---|---|
| Tam füzyon (K1+K2+K3+K4) | 0.972 ± 0.007 | 0.649 ± 0.048 | 0.317 ± 0.076 | 0.122 ± 0.032 | — |
| − K1 içerik | 0.937 ± 0.032 | 0.526 ± 0.066 | 0.308 ± 0.020 | 0.253 ± 0.160 | -0.123 |
| − K2 zamanlama | 0.976 ± 0.004 | 0.570 ± 0.011 | 0.102 ± 0.011 | 0.068 ± 0.006 | -0.079 |
| − K3 süreç fiziği | 0.945 ± 0.032 | 0.577 ± 0.057 | 0.200 ± 0.038 | 0.304 ± 0.206 | -0.072 |
| − K4 elektriksel | 0.977 ± 0.006 | 0.641 ± 0.011 | 0.269 ± 0.030 | 0.072 ± 0.006 | -0.008 |
| Yalnız protokol (K1+K2) | 0.951 ± 0.008 | 0.656 ± 0.047 | 0.356 ± 0.096 | 0.346 ± 0.111 | +0.007 |

## Test B — eğitimde görülmemiş saldırgan cihaz (G3)

| Yapı | İkili F1 | Makro-F1 (15 sınıf) | Sahte-cevap ailesi F1 | Yanlış alarm | Δ Makro-F1 |
|---|---|---|---|---|---|
| Tam füzyon (K1+K2+K3+K4) | 0.927 ± 0.013 | 0.475 ± 0.058 | 0.164 ± 0.070 | 0.232 ± 0.230 | — |
| − K1 içerik | 0.872 ± 0.025 | 0.334 ± 0.046 | 0.212 ± 0.081 | 0.384 ± 0.197 | -0.141 |
| − K2 zamanlama | 0.882 ± 0.018 | 0.350 ± 0.025 | 0.063 ± 0.029 | 0.376 ± 0.245 | -0.124 |
| − K3 süreç fiziği | 0.861 ± 0.043 | 0.494 ± 0.056 | 0.174 ± 0.061 | 0.219 ± 0.094 | +0.019 |
| − K4 elektriksel | 0.977 ± 0.006 | 0.641 ± 0.011 | 0.269 ± 0.030 | 0.072 ± 0.006 | +0.166 |
| Yalnız protokol (K1+K2) | 0.951 ± 0.008 | 0.656 ± 0.047 | 0.356 ± 0.096 | 0.346 ± 0.111 | +0.181 |
