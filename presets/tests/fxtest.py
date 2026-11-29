import json,subprocess,numpy as np
SO="/home/claude/mpc-plugin-builder-sdk/plugins/MicroKLONE/build/native/microklone.so";SR=44100
d=json.load(open('/home/claude/mpc-plugin-builder-sdk/plugins/MicroKLONE/build/params.json'))
idx={p['name']:i for i,p in enumerate(d['params'])}
db=lambda v:20*np.log10(max(v,1e-9))
def run(name,sets,notes,secs=4.0,prog=0):
    sc=[f"0 program {prog}"]+[f"1 param {idx[k]} {v}" for k,v in sets.items()]
    for j,n in enumerate(notes): sc.append(f"{200+j*10} noteon {n} 100")
    for n in notes: sc.append(f"{int(1.5*SR)} noteoff {n} 0")
    open("t.txt","w").write("\n".join(sc)+"\n")
    subprocess.run(["./harness",SO,"t.txt","t.raw",str(secs)],check=True)
    a=np.fromfile("t.raw",dtype=np.float32).reshape(-1,2)
    dry=np.sqrt((a[int(.3*SR):int(1.4*SR)]**2).mean()); tail=np.sqrt((a[int(2.5*SR):int(3.5*SR)]**2).mean())
    print(f"{name:28s} finite={np.isfinite(a).all()} peak={db(np.abs(a).max()):6.1f} rms={db(dry):6.1f} tail={db(tail):6.1f}")
    return a
print([k for k in idx if 'Reverb' in k or 'Flanger' in k or 'Shimmer' in k])
n=[60]
run("dry",{},n)
run("flanger",{"Flanger On":1,"Flanger Mix":0.7},n)
run("room",{"Reverb On":1,"Reverb Type":0,"Reverb Mix":0.5},n)
run("hall",{"Reverb On":1,"Reverb Type":0.34,"Reverb Mix":0.5},n)
run("plate",{"Reverb On":1,"Reverb Type":0.67,"Reverb Mix":0.5},n)
run("shimmer",{"Reverb On":1,"Reverb Type":1.0,"Reverb Mix":0.5},n)
run("shimmer long max",{"Reverb On":1,"Reverb Type":1.0,"Reverb Mix":1.0,"Shimmer Amount":1.0,"Reverb Decay":1.0},[60,64,67],secs=8.0)
run("16 notes",{},list(range(48,64)))
run("16 notes+all fx",{"Reverb On":1,"Reverb Type":1.0,"Flanger On":1,"Phaser On":1,"Chorus On":1,"Delay On":1},list(range(48,64)))
print("---")
for t,nm in [(0,"room"),(0.34,"hall"),(0.67,"plate")]:
    run("mix100 "+nm,{"Reverb On":1,"Reverb Type":t,"Reverb Mix":1.0},[60])
a=run("chord 6",{},[48,52,55,59,62,65]); 
a=run("chord 16",{},list(range(48,64)))
