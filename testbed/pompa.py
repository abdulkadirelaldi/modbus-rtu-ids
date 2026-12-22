"""Pompa slave'ine (adres 2) Modbus FC05 ile coil0 yaz: ON/OFF.
    python pompa.py COM4 on   |  python pompa.py COM4 off
"""
import sys, time, serial

def crc16(data: bytes) -> bytes:
    crc = 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if (crc & 1) else (crc >> 1)
    return bytes([crc & 0xFF, (crc >> 8) & 0xFF])

port = sys.argv[1] if len(sys.argv) > 1 else "COM4"
ac = (len(sys.argv) > 2 and sys.argv[2].lower() == "on")
deger = b"\xFF\x00" if ac else b"\x00\x00"       # FC05: ON=0xFF00, OFF=0x0000
cerceve = b"\x02\x05\x00\x00" + deger             # addr=2, FC=05, coil=0
cerceve += crc16(cerceve)

s = serial.Serial(port, 19200, parity=serial.PARITY_EVEN, bytesize=8, stopbits=1, timeout=0.5)
s.reset_input_buffer()
s.write(cerceve)
time.sleep(0.2)
cevap = s.read(16)
s.close()
print(f"gonderildi ({'ON' if ac else 'OFF'}):", cerceve.hex())
print("cevap:", cevap.hex() if cevap else "(yok)")
# FC05 cevabi: istekle AYNI echo olmali
print("DURUM:", "OK (echo)" if cevap[:6] == cerceve[:6] else "cevap beklenenden farkli/yok")
