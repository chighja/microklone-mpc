import subprocess, numpy as np, json, sys, os
sys.path.insert(0,"presets_micro")
BANKS=__import__("spec_mk").BANKS
SO="/home/claude/mpc-plugin-builder-sdk/plugins/MicroKLONE/build/native/microklone.so"; SR=44100
db=lambda v:20*np.log10(max(v,1e-9))
out=[]
i=0
for bank,items in BANKS:
    for name,d in items:
        poly=d['kMode']==0; notes=[48,52,55] if poly else [48]
        sc=[f"0 program {i}"]+[f"200 noteon {n} 100" for n in notes]+[f"{int(2.5*SR)} noteoff {n} 0" for n in notes]
        open("m.txt","w").write("\n".join(sc)+"\n")
        subprocess.run(["./harness",SO,"m.txt","m.raw","4.5"],check=True)
        a=np.fromfile("m.raw",dtype=np.float32).reshape(-1,2); m=a.mean(axis=1)
        w=SR//2; best=-200
        for t in range(0,len(m)-w,w//4): best=max(best,db(np.sqrt((m[t:t+w]**2).mean())))
        out.append((i,bank,name,float(round(best,1)),float(round(db(np.abs(a).max()),1)))); i+=1
json.dump(out,open("/tmp/meas.json","w"))
low=[o for o in out if o[3]<-45]
print(len(low),low[:40])
