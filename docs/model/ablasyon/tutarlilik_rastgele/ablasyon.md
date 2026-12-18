# Dört-kanıt ablasyonu — göz: tutarlilik, eğitim cihazı: rastgele — SENTETİK veri (sanal hat)

Gece bazlı ayrım: G1+G2 eğitim, G3 test. Elektriksel (K4) ve kablosuz (K3'ün bir kısmı) kanıtlar model/kanit.py'deki açık varsayımlarla simüle edildi; gerçek donanım sonuçları ayrı tabloda verilecek.
Tekrar: 5 seed, ortalama ± std. Δ = tam füzyona göre Makro-F1 farkı.

## Test A — aynı saldırgan cihaz (G3)

| Yapı | İkili F1 | Makro-F1 (15 sınıf) | Sahte-cevap ailesi F1 | Yanlış alarm | Δ Makro-F1 |
|---|---|---|---|---|---|
| Tam füzyon (K1+K2+K3+K4) | 0.958 ± 0.012 | 0.497 ± 0.017 | 0.184 ± 0.077 | 0.134 ± 0.065 | — |
| − K1 içerik | 0.928 ± 0.015 | 0.381 ± 0.024 | 0.184 ± 0.057 | 0.215 ± 0.109 | -0.115 |
| − K2 zamanlama | 0.950 ± 0.013 | 0.494 ± 0.009 | 0.180 ± 0.014 | 0.089 ± 0.064 | -0.003 |
| − K3 süreç fiziği | 0.962 ± 0.006 | 0.537 ± 0.046 | 0.263 ± 0.083 | 0.127 ± 0.049 | +0.041 |
| − K4 elektriksel | 0.978 ± 0.004 | 0.650 ± 0.047 | 0.298 ± 0.097 | 0.086 ± 0.009 | +0.154 |
| Yalnız protokol (K1+K2) | 0.943 ± 0.013 | 0.639 ± 0.042 | 0.337 ± 0.079 | 0.392 ± 0.161 | +0.143 |
| K2+K3 (öneriden − K1) | 0.954 ± 0.012 | 0.516 ± 0.019 | 0.271 ± 0.051 | 0.195 ± 0.098 | +0.019 |
| K1+K3 (öneriden − K2) | 0.981 ± 0.005 | 0.594 ± 0.035 | 0.156 ± 0.089 | 0.084 ± 0.010 | +0.097 |

## Test B — eğitimde görülmemiş saldırgan cihaz (G3)

| Yapı | İkili F1 | Makro-F1 (15 sınıf) | Sahte-cevap ailesi F1 | Yanlış alarm | Δ Makro-F1 |
|---|---|---|---|---|---|
| Tam füzyon (K1+K2+K3+K4) | 0.957 ± 0.020 | 0.507 ± 0.030 | 0.106 ± 0.020 | 0.253 ± 0.098 | — |
| − K1 içerik | 0.930 ± 0.026 | 0.373 ± 0.037 | 0.113 ± 0.052 | 0.266 ± 0.080 | -0.133 |
| − K2 zamanlama | 0.966 ± 0.014 | 0.492 ± 0.034 | 0.089 ± 0.033 | 0.122 ± 0.079 | -0.015 |
| − K3 süreç fiziği | 0.942 ± 0.013 | 0.535 ± 0.022 | 0.153 ± 0.050 | 0.276 ± 0.110 | +0.028 |
| − K4 elektriksel | 0.978 ± 0.004 | 0.650 ± 0.047 | 0.298 ± 0.097 | 0.086 ± 0.009 | +0.144 |
| Yalnız protokol (K1+K2) | 0.943 ± 0.013 | 0.639 ± 0.042 | 0.337 ± 0.079 | 0.392 ± 0.161 | +0.133 |
| K2+K3 (öneriden − K1) | 0.954 ± 0.012 | 0.516 ± 0.019 | 0.271 ± 0.051 | 0.195 ± 0.098 | +0.009 |
| K1+K3 (öneriden − K2) | 0.981 ± 0.005 | 0.594 ± 0.035 | 0.156 ± 0.089 | 0.084 ± 0.010 | +0.087 |
