import json,subprocess,wave,os,sys
S=json.load(open('satirlar.json'))
RATE=22050; HEAD=0.7; GAP=0.45; TAIL=1.1
os.makedirs('ses',exist_ok=True)
Z={}
only=sys.argv[1:]  # sadece bu sahneleri yeniden üret
for sc in S:
    sid=sc['id']; frames=[]; cues=[]; ends=[]; t=HEAD
    pcm=b'\x00\x00'*int(HEAD*RATE)
    for i,l in enumerate(sc['lines']):
        v=l.split('||')[-1]
        f=f'ses/{sid}_{i:02d}.wav'
        if not os.path.exists(f) or (only and sid in only):
            subprocess.run(['say','-v','Yelda','-r','178','--data-format=LEI16@22050','-o',f,v],check=True)
        w=wave.open(f); d=w.readframes(w.getnframes()); dur=w.getnframes()/RATE; w.close()
        cues.append(round(t,3)); ends.append(round(t+dur,3))
        pcm+=d; t+=dur
        g=GAP if i<len(sc['lines'])-1 else TAIL
        pcm+=b'\x00\x00'*int(g*RATE); t+=g
    o=wave.open(f'ses/sahne_{sid}.wav','wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(RATE); o.writeframes(pcm); o.close()
    Z[sid]={'cues':cues,'ends':ends,'dur':round(len(pcm)/2/RATE,3)}
open('zaman.js','w').write('window.ZAMAN='+json.dumps(Z)+';')
tot=sum(z['dur'] for z in Z.values()); print('toplam',round(tot/60,2),'dk'); print({k:v['dur'] for k,v in Z.items()})
