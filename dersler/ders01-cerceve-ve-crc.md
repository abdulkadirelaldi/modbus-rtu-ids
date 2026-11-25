# Ders 1 — Modbus RTU çerçevesi ve CRC (özet not)

## Çerçeve
`[adres][fonksiyon][veri...][CRC düşük][CRC yüksek]` — en fazla 256 bayt.

Örnek: slave 2'den register 0'ı oku
```
02  03  00 00  00 01  84 39
adr FC  başlangıç adet CRC(düşük, yüksek)
```
Cevap (değer 75): `02 03 02 00 4B BC 73` — `02` = kaç bayt veri geldiği.

## Fonksiyon kodları (projede kullanılanlar)
| FC | Anlam | Nerede |
|---|---|---|
| 01 | Coil oku | Pompa durumu |
| 03 | Holding register oku | Ayar noktaları, eşikler |
| 04 | Input register oku | Sıcaklık, seviye, akım |
| 05 | Tek coil yaz (`FF00`=açık, `0000`=kapalı) | Pompa aç/kapa — C2 hedefi |
| 06 | Tek register yaz | Ayar noktası — S1 hedefi |
| 16 (0x10) | Çoklu register yaz | C2 |
| FC + 0x80 | İstisna cevabı | C5 keşif izi |

## Adresleme tuzağı
`40001` = "holding register #1" gösterimi → hatta giden adres **0**. `30001` → FC04, adres 0. `00001` → coil, adres 0.

## CRC-16/MODBUS
Başlangıç 0xFFFF, polinom 0xA001 (0x8005'in yansıtılmışı), önce düşük bayt gönderilir.
Kontrol hilesi: CRC dahil bütün çerçevenin CRC'si **0** çıkar.

**CRC kazara bozulmayı yakalar, sahteciliği yakalamaz:** algoritma herkese açık, anahtar yok. Saldırgan da doğru CRC'yi hesaplar. Bu yüzden projede saldırı çerçeveleri CRC'den geçer; tespit içerik, zamanlama ve bağlamdan yapılmak zorunda.

## Zamanlama (8E1 = 11 bit/karakter)
| Baud | 1 karakter | t1.5 | t3.5 (çerçeve sınırı) | 8 baytlık istek |
|---|---|---|---|---|
| 9600 | 1,146 ms | 1,72 ms | 4,01 ms | 9,2 ms |
| 19200 | 0,573 ms | 0,86 ms | 2,01 ms | 4,6 ms |
| >19200 | — | 750 µs sabit | 1,75 ms sabit | — |

Neden çift parite (8E1)? Spesifikasyonun varsayılanı. Paritesiz kullanılırsa 2 durma biti gerekir (karakter yine 11 bit).

## Jüri soruları
1. CRC varken saldırgan nasıl sahte komut gönderebiliyor?
2. Modbus RTU'da mesajın bittiğini cihaz nereden anlar?
3. 40001 ile adres 0 arasındaki ilişki ne?
