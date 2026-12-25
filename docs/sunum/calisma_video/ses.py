"""Seslendirme: her satırı sese çevirir, sahne sürelerini zaman.js'e yazar.

ELEVENLABS_API_KEY ortam değişkeni varsa ElevenLabs (eleven_multilingual_v2), yoksa macOS 'say' (Yelda).
Ses kimliği: ELEVENLABS_VOICE_ID (varsayılan aşağıda). Anahtar asla dosyaya yazılmaz.
    node -e "..." > satirlar.json   (render.sh yapar)
    python3 ses.py
"""
import json
import os
import subprocess
import sys
import urllib.request
import wave

S = json.load(open("satirlar.json", encoding="utf-8"))
RATE = 22050
HEAD, GAP, TAIL = 0.5, 0.3, 0.8
ANAHTAR = os.environ.get("ELEVENLABS_API_KEY")
SES_ID = os.environ.get("ELEVENLABS_VOICE_ID", "iP95p4xoKVk53GoZ742B")
KLASOR = "ses_el" if ANAHTAR else "ses_say"
os.makedirs(KLASOR, exist_ok=True)


def eleven(metin: str, cikti: str) -> None:
    istek = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{SES_ID}?output_format=pcm_22050",
        data=json.dumps({"text": metin, "model_id": "eleven_multilingual_v2",
                         "voice_settings": {"stability": 0.4, "similarity_boost": 0.8, "style": 0.3, "speed": 1.12}}).encode(),
        headers={"xi-api-key": ANAHTAR, "Content-Type": "application/json"})
    pcm = urllib.request.urlopen(istek, timeout=120).read()
    with wave.open(cikti, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(pcm)


def say(metin: str, cikti: str) -> None:
    subprocess.run(["say", "-v", "Yelda", "-r", "196", f"--data-format=LEI16@{RATE}", "-o", cikti, metin],
                   check=True)


from concurrent.futures import ThreadPoolExecutor
isler = [(l.split("||")[-1], f"{KLASOR}/{sc['id']}_{i:02d}.wav") for sc in S for i, l in enumerate(sc["lines"])]
def _yap(a):
    for deneme in range(4):
        try:
            if not os.path.exists(a[1]): (eleven if ANAHTAR else say)(*a)
            return
        except Exception as e:
            print("tekrar", a[1], e, flush=True); import time; time.sleep(3)
with ThreadPoolExecutor(4) as ex: list(ex.map(_yap, isler))
Z = {}
for sc in S:
    sid = sc["id"]
    cues, ends, t = [], [], HEAD
    pcm = b"\x00\x00" * int(HEAD * RATE)
    for i, satir in enumerate(sc["lines"]):
        metin = satir.split("||")[-1]
        f = f"{KLASOR}/{sid}_{i:02d}.wav"
        if not os.path.exists(f) or sid in sys.argv[1:]:
            (eleven if ANAHTAR else say)(metin, f)
        with wave.open(f) as w:
            d = w.readframes(w.getnframes()); sure = w.getnframes() / w.getframerate()
        cues.append(round(t, 3)); ends.append(round(t + sure, 3))
        pcm += d; t += sure
        bosluk = GAP if i < len(sc["lines"]) - 1 else TAIL
        pcm += b"\x00\x00" * int(bosluk * RATE); t += bosluk
    with wave.open(f"{KLASOR}/sahne_{sid}.wav", "wb") as o:
        o.setnchannels(1); o.setsampwidth(2); o.setframerate(RATE); o.writeframes(pcm)
    Z[sid] = {"cues": cues, "ends": ends, "dur": round(len(pcm) / 2 / RATE, 3), "ses": f"{KLASOR}/sahne_{sid}.wav"}
    print(sid, Z[sid]["dur"], flush=True)
open("zaman.js", "w").write("window.ZAMAN=" + json.dumps(Z) + ";")
print("toplam dk", round(sum(z["dur"] for z in Z.values()) / 60, 2), "·", "ElevenLabs" if ANAHTAR else "yerel ses (Yelda)")
