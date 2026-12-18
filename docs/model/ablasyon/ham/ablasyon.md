# Dört-kanıt ablasyonu — göz: ham, eğitim cihazı: pi4 — SENTETİK veri (sanal hat)

Gece bazlı ayrım: G1+G2 eğitim, G3 test. Elektriksel (K4) ve kablosuz (K3'ün bir kısmı) kanıtlar model/kanit.py'deki açık varsayımlarla simüle edildi; gerçek donanım sonuçları ayrı tabloda verilecek.
Tekrar: 5 seed, ortalama ± std. Δ = tam füzyona göre Makro-F1 farkı.

## Test A — aynı saldırgan cihaz (G3)

| Yapı | İkili F1 | Makro-F1 (15 sınıf) | Sahte-cevap ailesi F1 | Yanlış alarm | Δ Makro-F1 |
|---|---|---|---|---|---|
| Tam füzyon (K1+K2+K3+K4) | 0.986 ± 0.007 | 0.528 ± 0.032 | 0.072 ± 0.030 | 0.063 ± 0.042 | — |
| − K1 içerik | 0.974 ± 0.007 | 0.481 ± 0.022 | 0.154 ± 0.055 | 0.099 ± 0.052 | -0.047 |
| − K2 zamanlama | 0.988 ± 0.003 | 0.527 ± 0.021 | 0.072 ± 0.031 | 0.053 ± 0.025 | -0.001 |
| − K3 süreç fiziği | 0.971 ± 0.018 | 0.542 ± 0.020 | 0.102 ± 0.046 | 0.068 ± 0.026 | +0.013 |
| − K4 elektriksel | 0.985 ± 0.007 | 0.542 ± 0.023 | 0.061 ± 0.040 | 0.084 ± 0.045 | +0.013 |
| Yalnız protokol (K1+K2) | 0.989 ± 0.003 | 0.543 ± 0.018 | 0.071 ± 0.051 | 0.043 ± 0.023 | +0.015 |

## Test B — eğitimde görülmemiş saldırgan cihaz (G3)

| Yapı | İkili F1 | Makro-F1 (15 sınıf) | Sahte-cevap ailesi F1 | Yanlış alarm | Δ Makro-F1 |
|---|---|---|---|---|---|
| Tam füzyon (K1+K2+K3+K4) | 0.918 ± 0.021 | 0.376 ± 0.064 | 0.072 ± 0.065 | 0.316 ± 0.364 | — |
| − K1 içerik | 0.874 ± 0.012 | 0.225 ± 0.051 | 0.108 ± 0.037 | 0.456 ± 0.185 | -0.151 |
| − K2 zamanlama | 0.920 ± 0.029 | 0.348 ± 0.024 | 0.083 ± 0.029 | 0.324 ± 0.356 | -0.027 |
| − K3 süreç fiziği | 0.933 ± 0.025 | 0.397 ± 0.039 | 0.054 ± 0.037 | 0.137 ± 0.097 | +0.021 |
| − K4 elektriksel | 0.985 ± 0.007 | 0.542 ± 0.023 | 0.061 ± 0.040 | 0.084 ± 0.045 | +0.166 |
| Yalnız protokol (K1+K2) | 0.989 ± 0.003 | 0.543 ± 0.018 | 0.071 ± 0.051 | 0.043 ± 0.023 | +0.167 |
