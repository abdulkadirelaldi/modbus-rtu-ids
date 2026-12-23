#!/bin/bash
# Tam video: satırlar → ses → kareler → birleştir. ELEVENLABS_API_KEY varsa ElevenLabs sesi kullanılır.
# PUPPETEER_YOLU: puppeteer-core paket klasörü (npm install puppeteer-core).
set -e
cd "$(dirname "$0")"
node -e "const S=require('./sahneler.js');require('fs').writeFileSync('satirlar.json',JSON.stringify(S.map(s=>({id:s.id,lines:s.lines})),null,1))"
# ./render.sh devam → sesi yeniden üretmeden, biten sahneleri atlayarak sürdürür.
if [ "$1" != "devam" ]; then python3 ses.py; rm -rf parca; fi
node render.js video
(cd parca && ls v[0-9][0-9].mp4) | sed "s/^/file '/;s/$/'/" > parca/liste.txt
ffmpeg -v error -y -f concat -safe 0 -i parca/liste.txt -c copy ../Sergi_Anlatim_Videosu.mp4
echo "bitti: $(ffprobe -v error -show_entries format=duration -of csv=p=0 ../Sergi_Anlatim_Videosu.mp4) sn"
