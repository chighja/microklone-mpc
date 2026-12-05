import json,subprocess,sys,re,ast
sys.path.insert(0,"presets_micro")
import os; BANKS=__import__(os.environ.get("SPEC","spec")).BANKS
names=[f"{b} {n}" for b,items in BANKS for n,_ in items]
out=subprocess.run(["python3","sweep_micro.py"],capture_output=True,text=True).stdout
m=re.search(r"issues (\[.*\])",out)
iss=eval(m.group(1).replace("np.float32","float")) if m else []
v=json.load(open("presets_micro/volumes.json"))
for nm,kind,pk in iss:
    if kind=='peak':
        i=names.index(nm); v[str(i)]=round(v[str(i)]-(pk+3.0),1)
json.dump(v,open("presets_micro/volumes.json","w")); print(len(iss),"trimmed")
