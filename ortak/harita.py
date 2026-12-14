"""Register haritası: slave'ler, master, saldırı aracı ve firmware aynı tabloyu kullanır.

Adresler hatta giden (0'dan başlayan) adreslerdir: 30001 -> FC04 adres 0.
Rapordaki Ek A'dan tek fark: seviye % yerine % x 10. Böylece kayma saldırısı
ve fizik kontrolü 0,1 puanlık çözünürlükle çalışır.
"""
S1_SICAKLIK, S2_POMPA, S3_TANK = 1, 2, 3

# Input register (FC04)
S1_IR_SICAKLIK = 0      # C x 10
S1_IR_NEM = 1           # % x 10
S2_IR_AKIM = 0          # A x 100
S3_IR_SEVIYE = 0        # % x 10

# Holding register (FC03 / FC06)
S1_HR_ALARM = 0         # C x 10
S2_HR_HIZ = 0           # % (0..100)
S3_HR_ESIK = 0          # % x 10

# Coil (FC01 / FC05)
S2_COIL_POMPA = 0
ACIK, KAPALI = 0xFF00, 0x0000

BAUD, PARITE = 19200, "E"
