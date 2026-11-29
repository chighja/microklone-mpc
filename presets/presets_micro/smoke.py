from base import *
BANKS=[("T",[(f"w{i}",mk(o1=(w,50,0),f=('lp24',18000,0,0,0),e2=(1,100,100,100),vol=-6)) for i,w in enumerate(O1W)]+
 [("sync",mk(o1=('saw',50,0),o2=('saw','sync',7,0),lv=(0,100,0),f=('lp24',9000,10,0,0))),
  ("ring",mk(o1=('sin',0,0),o2=('tri','ring',7,0),lv=(0,100,0),f=('lp24',9000,10,0,0))),
  ("bp",mk(f=('bp',1000,60,0,0))),("hp",mk(f=('hp',1000,10,0,0))),("lp12",mk(f=('lp12',1000,40,0,0))),
  ("arp",mk(arp=dict(type='up',range=2,res='1/16'))),("mono",mk(mode='mono',glide=3)),("uni",mk(mode='uni',det=30)),
  ("patch",mk(pt=(('lfo1','cut',60),('wheel','pitch',20),('vel','amp',30),('eg1','pitch2',10))))])]
