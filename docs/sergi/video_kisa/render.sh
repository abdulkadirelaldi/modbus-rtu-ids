#!/bin/bash
# Kısa sergi videosu (~4-5 dk): satırlar → ses → kareler → birleştir.
# ElevenLabs için: ELEVENLABS_API_KEY=... ./render.sh   (anahtar yalnız ortam değişkeninde kalır, dosyaya yazılmaz)
# Ses kimliği değiştirmek için: ELEVENLABS_VOICE_ID=...   ·   ./render.sh devam → sesi yeniden üretmeden sürdürür.
set -e
cd "$(dirname "$0")"
export PUPPETEER_YOLU="${PUPPETEER_YOLU:-/private/tmp/claude-501/s/756768157746/scratchpad/vidtool/node_modules/puppeteer-core}"
node -e "const S=require('./sahneler.js');require('fs').writeFileSync('satirlar.json',JSON.stringify(S.map(s=>({id:s.id,lines:s.lines})),null,1))"
if [ "$1" != "devam" ]; then python3 ses.py; rm -rf parca; fi
node render.js video
(cd parca && ls v[0-9][0-9].mp4) | sed "s/^/file '/;s/$/'/" > parca/liste.txt
ffmpeg -v error -y -f concat -safe 0 -i parca/liste.txt -c copy ../Sergi_Kisa_Video.mp4
echo "bitti: $(ffprobe -v error -show_entries format=duration -of csv=p=0 ../Sergi_Kisa_Video.mp4) sn"
