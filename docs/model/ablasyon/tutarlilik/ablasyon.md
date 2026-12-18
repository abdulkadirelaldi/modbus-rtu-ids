# Dört-kanıt ablasyonu — göz: tutarlilik, eğitim cihazı: pi4 — SENTETİK veri (sanal hat)

Gece bazlı ayrım: G1+G2 eğitim, G3 test. Elektriksel (K4) ve kablosuz (K3'ün bir kısmı) kanıtlar model/kanit.py'deki açık varsayımlarla simüle edildi; gerçek donanım sonuçları ayrı tabloda verilecek.
Tekrar: 5 seed, ortalama ± std. Δ = tam füzyona göre Makro-F1 farkı.

## Test A — aynı saldırgan cihaz (G3)

| Yapı | İkili F1 | Makro-F1 (15 sınıf) | Sahte-cevap ailesi F1 | Yanlış alarm | Δ Makro-F1 |
|---|---|---|---|---|---|
| Tam füzyon (K1+K2+K3+K4) | 0.986 ± 0.008 | 0.539 ± 0.016 | 0.077 ± 0.025 | 0.061 ± 0.022 | — |
| − K1 içerik | 0.966 ± 0.007 | 0.495 ± 0.019 | 0.132 ± 0.035 | 0.127 ± 0.055 | -0.044 |
| − K2 zamanlama | 0.980 ± 0.008 | 0.530 ± 0.011 | 0.063 ± 0.035 | 0.051 ± 0.008 | -0.009 |
| − K3 süreç fiziği | 0.982 ± 0.009 | 0.571 ± 0.023 | 0.156 ± 0.033 | 0.071 ± 0.041 | +0.031 |
| − K4 elektriksel | 0.985 ± 0.007 | 0.542 ± 0.023 | 0.061 ± 0.040 | 0.084 ± 0.045 | +0.002 |
| Yalnız protokol (K1+K2) | 0.989 ± 0.003 | 0.543 ± 0.018 | 0.071 ± 0.051 | 0.043 ± 0.023 | +0.004 |

## Test B — eğitimde görülmemiş saldırgan cihaz (G3)

| Yapı | İkili F1 | Makro-F1 (15 sınıf) | Sahte-cevap ailesi F1 | Yanlış alarm | Δ Makro-F1 |
|---|---|---|---|---|---|
| Tam füzyon (K1+K2+K3+K4) | 0.929 ± 0.042 | 0.288 ± 0.026 | 0.032 ± 0.019 | 0.592 ± 0.390 | — |
| − K1 içerik | 0.876 ± 0.023 | 0.145 ± 0.044 | 0.031 ± 0.026 | 0.891 ± 0.095 | -0.143 |
| − K2 zamanlama | 0.927 ± 0.020 | 0.314 ± 0.027 | 0.053 ± 0.031 | 0.403 ± 0.241 | +0.026 |
| − K3 süreç fiziği | 0.849 ± 0.045 | 0.293 ± 0.037 | 0.025 ± 0.011 | 0.780 ± 0.337 | +0.005 |
| − K4 elektriksel | 0.985 ± 0.007 | 0.542 ± 0.023 | 0.061 ± 0.040 | 0.084 ± 0.045 | +0.254 |
| Yalnız protokol (K1+K2) | 0.989 ± 0.003 | 0.543 ± 0.018 | 0.071 ± 0.051 | 0.043 ± 0.023 | +0.255 |
