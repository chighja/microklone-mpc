import json,subprocess,sys,re,os
import numpy as np
sys.path.insert(0,"presets_micro")
BANKS=__import__("spec_mk").BANKS
names=[f"{b} {n}" for b,items in BANKS for n,_ in items]
out=subprocess.run(["python3","sweep_micro.py"],capture_output=True,text=True,env={**os.environ,"SPEC":"spec_mk"}).stdout
m=re.search(r"issues (\[.*\])",out); iss=eval(m.group(1),{"np":np})
v=json.load(open("presets_micro/volumes.json")); n=0
for it in iss:
    if it[1]=='peak':
        i=names.index(it[0]); v[str(i)]=round(v[str(i)]-(float(it[2])+3.0),1); n+=1
json.dump(v,open("presets_micro/volumes.json","w")); print(n,"trimmed", [i for i in iss if i[1]=='silent' and i[2]==[36]][:5])
