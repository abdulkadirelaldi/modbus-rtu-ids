import json,subprocess,wave,os,sys,urllib.request,time
S=json.load(open('satirlar.json'))
EDGE='../ttsenv/bin/edge-tts'
VOICE='tr-TR-AhmetNeural'
RATE=22050; HEAD=0.6; GAP=0.35; TAIL=1.0
os.makedirs('sesA',exist_ok=True)
def tts(text,out):
    text=text.split('||')[0]
    for a in range(4):
        r=subprocess.run([EDGE,'--voice',VOICE,'--rate=+4%','--text',text,'--write-media',out+'.mp3'],capture_output=True)
        if r.returncode==0 and os.path.getsize(out+'.mp3')>1000: break
        print('tekrar',r.stderr[-200:],flush=True); time.sleep(3)
    subprocess.run(['ffmpeg','-v','error','-y','-i',out+'.mp3','-af','silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse','-ar',str(RATE),'-ac','1',out],check=True)
Z={}
for sc in S:
    sid=sc['id']; cues=[]; ends=[]; t=HEAD; pcm=b'\x00\x00'*int(HEAD*RATE)
    for i,l in enumerate(sc['lines']):
        f=f'sesA/{sid}_{i:02d}.wav'
        if not os.path.exists(f): tts(l,f)
        w=wave.open(f); d=w.readframes(w.getnframes()); dur=w.getnframes()/RATE; w.close()
        cues.append(round(t,3)); ends.append(round(t+dur,3)); pcm+=d; t+=dur
        g=GAP if i<len(sc['lines'])-1 else TAIL; pcm+=b'\x00\x00'*int(g*RATE); t+=g
    o=wave.open(f'sesA/sahne_{sid}.wav','wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(RATE); o.writeframes(pcm); o.close()
    Z[sid]={'cues':cues,'ends':ends,'dur':round(len(pcm)/2/RATE,3)}
    print(sid,Z[sid]['dur'],flush=True)
open('zaman.js','w').write('window.ZAMAN='+json.dumps(Z)+';')
print('toplam dk',round(sum(z['dur'] for z in Z.values())/60,2))
