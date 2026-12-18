# Dört-kanıt ablasyonu — göz: tutarlilik, eğitim cihazı: rastgele — SENTETİK veri (sanal hat)

Gece bazlı ayrım: G1+G2 eğitim, G3 test. Elektriksel (K4) ve kablosuz (K3'ün bir kısmı) kanıtlar model/kanit.py'deki açık varsayımlarla simüle edildi; gerçek donanım sonuçları ayrı tabloda verilecek.
Tekrar: 5 seed, ortalama ± std. Δ = tam füzyona göre Makro-F1 farkı.

## Test A — aynı saldırgan cihaz (G3)

| Yapı | İkili F1 | Makro-F1 (15 sınıf) | Sahte-cevap ailesi F1 | Yanlış alarm | Δ Makro-F1 |
|---|---|---|---|---|---|
| Tam füzyon (K1+K2+K3+K4) | 0.955 ± 0.010 | 0.481 ± 0.022 | 0.053 ± 0.022 | 0.284 ± 0.095 | — |
| − K1 içerik | 0.938 ± 0.021 | 0.407 ± 0.034 | 0.089 ± 0.025 | 0.289 ± 0.179 | -0.075 |
| − K2 zamanlama | 0.968 ± 0.011 | 0.484 ± 0.032 | 0.036 ± 0.013 | 0.076 ± 0.045 | +0.003 |
| − K3 süreç fiziği | 0.950 ± 0.014 | 0.505 ± 0.021 | 0.129 ± 0.018 | 0.268 ± 0.141 | +0.024 |
| − K4 elektriksel | 0.984 ± 0.011 | 0.529 ± 0.012 | 0.066 ± 0.019 | 0.096 ± 0.062 | +0.047 |
| Yalnız protokol (K1+K2) | 0.989 ± 0.003 | 0.543 ± 0.018 | 0.071 ± 0.051 | 0.043 ± 0.023 | +0.062 |
| K2+K3 (öneriden − K1) | 0.978 ± 0.005 | 0.493 ± 0.041 | 0.116 ± 0.031 | 0.129 ± 0.037 | +0.012 |
| K1+K3 (öneriden − K2) | 0.989 ± 0.003 | 0.529 ± 0.014 | 0.072 ± 0.030 | 0.051 ± 0.023 | +0.048 |
| CNN–BiGRU, hat öznitelikleri (12) | 0.990 ± 0.003 | 0.557 ± 0.010 | 0.075 ± 0.025 | 0.035 ± 0.015 | +0.076 |

## Test B — eğitimde görülmemiş saldırgan cihaz (G3)

| Yapı | İkili F1 | Makro-F1 (15 sınıf) | Sahte-cevap ailesi F1 | Yanlış alarm | Δ Makro-F1 |
|---|---|---|---|---|---|
| Tam füzyon (K1+K2+K3+K4) | 0.988 ± 0.002 | 0.510 ± 0.030 | 0.057 ± 0.024 | 0.048 ± 0.009 | — |
| − K1 içerik | 0.967 ± 0.011 | 0.397 ± 0.045 | 0.077 ± 0.018 | 0.096 ± 0.044 | -0.113 |
| − K2 zamanlama | 0.977 ± 0.008 | 0.496 ± 0.019 | 0.067 ± 0.021 | 0.053 ± 0.023 | -0.014 |
| − K3 süreç fiziği | 0.962 ± 0.020 | 0.512 ± 0.020 | 0.063 ± 0.011 | 0.127 ± 0.053 | +0.003 |
| − K4 elektriksel | 0.984 ± 0.011 | 0.529 ± 0.012 | 0.066 ± 0.019 | 0.096 ± 0.062 | +0.019 |
| Yalnız protokol (K1+K2) | 0.989 ± 0.003 | 0.543 ± 0.018 | 0.071 ± 0.051 | 0.043 ± 0.023 | +0.033 |
| K2+K3 (öneriden − K1) | 0.978 ± 0.005 | 0.493 ± 0.041 | 0.116 ± 0.031 | 0.129 ± 0.037 | -0.017 |
| K1+K3 (öneriden − K2) | 0.989 ± 0.003 | 0.529 ± 0.014 | 0.072 ± 0.030 | 0.051 ± 0.023 | +0.020 |
| CNN–BiGRU, hat öznitelikleri (12) | 0.990 ± 0.003 | 0.557 ± 0.010 | 0.075 ± 0.025 | 0.035 ± 0.015 | +0.047 |
