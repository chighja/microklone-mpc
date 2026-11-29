import subprocess,numpy as np,sys
sys.path.insert(0,"presets_micro")
from smoke import BANKS
SO="/home/claude/mpc-plugin-builder-sdk/plugins/MicroKLONE/build/native/microklone.so";SR=44100
db=lambda v:20*np.log10(max(v,1e-9))
names=[n for _,i in BANKS for n,_ in i]
for p,nm in enumerate(names):
    sc=[f"0 program {p}","200 noteon 69 100",f"{int(1.5*SR)} noteoff 69 0"]
    open("s.txt","w").write("\n".join(sc)+"\n")
    subprocess.run(["./harness",SO,"s.txt","s.raw","2.0"],check=True)
    a=np.fromfile("s.raw",dtype=np.float32).reshape(-1,2); m=a.mean(axis=1)
    seg=m[int(.2*SR):int(.7*SR)]
    f=np.fft.rfft(seg*np.hanning(len(seg))); fr=np.fft.rfftfreq(len(seg),1/SR)
    pk=fr[np.argmax(np.abs(f))]
    print(f"{nm:8s} finite={np.isfinite(a).all()} peak={db(np.abs(a).max()):6.1f} rms={db(np.sqrt((seg**2).mean())):6.1f} fpeak={pk:7.1f}")
