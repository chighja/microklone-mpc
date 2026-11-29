from base import *
def P(**b):
    return lambda **k: mk(**{**b,**k})
POLY=P(); MONO=P(mode='mono',glide=1,trig='single'); UNI=P(mode='uni',det=22,spr=80,trig='single')
SAW2=dict(o2=('saw','off',0,9),lv=(100,70,0))
DL=lambda **k:{**dict(div='1/8D',fb=35,mix=22),**k}
TRANCE=[
("Supersaw Lead",UNI(o1=('saw',70,0),o2=('saw','off',0,9),lv=(100,70,0),det=30,f=('lp24',6500,12,20,60),e2=(3,200,90,200),ch=CH,dl=DL(),l1=('tri',5.5,0),pt=(('wheel','pitch',10),))),
("Trance Gate Pad",POLY(o2=('saw','off',0,9),lv=(100,70,0),f=('lp24',3200,10,15,50),e2=(5,200,90,150),arp=dict(type='trig',res='1/16',gate=40),ch=CH2,dl=DL(fb=40,mix=26))),
("Rave Stab",POLY(lv=(100,70,0),o2=('saw','off',7,6),f=('lp24',2400,20,55,50),e1=(1,260,0,150),e2=(1,300,0,150),ch=CH,dl=DL())),
("Sync Trance Lead",MONO(o1=('saw',50,0),o2=('saw','sync',7,0),lv=(0,100,0),f=('lp24',6000,20,25,60),e1=(2,700,40,250),pt=(('eg1','pitch2',45),('wheel','pitch2',20)),dl=DL(fb=30,mix=18))),
("Acid Trance Arp",POLY(f=('lp24',900,55,55,30),e1=(1,180,0,120),e2=(1,200,50,100),arp=dict(type='up',range=2,res='1/16',gate=55),dl=DL())),
("Pluck Arp 16",POLY(o1=('sqr',40,0),f=('lp24',1800,20,50,60),e1=(1,220,0,120),e2=(1,260,0,120),arp=dict(type='up',range=2,res='1/16',gate=50),dl=DL(fb=40,mix=28))),
("Trance Pad",POLY(o2=('saw','off',0,9),lv=(100,70,0),o1=('saw',60,0),f=('lp24',2500,8,15,50),e2=(600,500,85,1200),ch=CH2,dl=DL(div='1/4',fb=35,mix=22))),
("Epic Chords",POLY(o2=('saw','off',0,9),lv=(100,70,0),f=('lp24',3000,10,40,60),e1=(60,500,55,300),e2=(30,300,90,350),ch=CH,dl=DL(fb=30,mix=18))),
("Uplifter Riser",POLY(o1=('noise',0,0),o2=('saw','off',0,0),lv=(100,40,0),f=('bp',400,60,100,0),e1=(3000,100,100,1000),e2=(1500,300,90,800),pt=(('eg1','pitch2',30),),ph=(0.3,70,800,50,6,40))),
("Gated Saw Chord",POLY(o2=('saw','off',0,9),lv=(100,70,0),f=('lp24',4000,12,10,50),e2=(2,200,95,100),arp=dict(type='trig',res='1/16',gate=30,swing=10),dl=DL())),
("Fifths Lead",MONO(**dict(o2=('saw','off',7,5),lv=(100,100,0)),f=('lp24',5000,18,25,60),e1=(3,500,50,250),l1=('tri',5.5,0),pt=(('lfo1','pitch',3),),dl=DL(fb=30,mix=18))),
("Trance Bass",MONO(**dict(o2=('saw','off',0,8),lv=(100,70,0)),f=('lp24',700,30,55,40),e1=(1,200,10,120),e2=(1,250,85,100))),
("Bell Arp",POLY(o1=('bell',50,0),f=('lp24',9000,5,0,70),e2=(1,900,0,500),arp=dict(type='up',range=2,res='1/16',gate=60),ch=CH,dl=DL(fb=45,mix=30))),
("Digi Arp",POLY(o1=('dig',30,0),f=('lp24',5000,15,30,60),e1=(1,300,10,200),e2=(1,350,20,200),arp=dict(type='alt1',range=2,res='1/16',gate=60),dl=DL(fb=40,mix=26))),
("Sweep Lead",MONO(o1=('saw',50,0),**dict(o2=('saw','off',0,8),lv=(100,80,0)),f=('lp24',2500,35,30,60),pt=(('lfo2','cut',35),('wheel','cut',40)),l2=('sin',0.6,0),dl=DL())),
("Dream Pad",POLY(o1=('vox',30,0),o2=('saw','off',0,8),lv=(80,70,0),f=('lp24',3500,10,10,50),e2=(900,600,85,1800),ph=(0.15,60,800,40,6,40),dl=DL(div='1/4',fb=45,mix=30))),
]
TECHNO=[
("Warehouse Stab",POLY(o1=('sqr',50,0),o2=('sqr','off',7,8),lv=(100,80,0),f=('lp24',1600,25,50,50),e1=(1,220,5,120),e2=(1,260,10,120),dl=DL(div='1/8',fb=40,mix=28))),
("Dub Chord",POLY(o1=('saw',50,0),o2=('saw','off',0,6),lv=(100,70,0),f=('lp24',1200,18,40,50),e1=(1,300,0,200),e2=(1,350,0,300),dl=DL(div='1/4D',fb=55,mix=38,damp=3500))),
("Acid Line",MONO(glide=3,f=('lp24',500,70,60,30),e1=(1,220,0,120),e2=(1,250,80,100),dist=15)),
("Detroit Strings",POLY(o2=('saw','off',0,9),lv=(100,70,0),f=('lp24',3500,6,10,60),e2=(250,400,90,500),ch=CH2)),
("Pulse Bass",MONO(o1=('sqr',30,0),f=('lp24',600,25,45,30),e1=(1,180,10,100),e2=(1,200,85,80))),
("Rubber Bass",MONO(o1=('saw',50,0),o2=('tri','off',0,3),lv=(100,70,0),f=('lp24',420,50,70,30),e1=(1,260,10,120),pt=(('eg1','pitch2',6),))),
("Hoover Lead",UNI(glide=3,det=35,o1=('saw',50,0),**dict(o2=('saw','off',0,15),lv=(100,100,0)),f=('lp24',3500,15,20,50),pt=(('lfo1','pitch',4),),l1=('tri',0.5,0),ch=CH2)),
("Ring Perc",POLY(o1=('tri',0,0),o2=('tri','ring',5,0),lv=(0,100,0),f=('lp24',9000,10,0,50),e2=(1,220,0,100),e1=(1,200,0,100),pt=(('eg2','pitch',55),),eq=dict(out=4))),
("Industrial Hit",POLY(o1=('noise',30,0),o2=('saw','off',-12,0),lv=(70,70,0),f=('lp24',2400,25,60,0),e1=(1,280,0,120),e2=(1,320,0,150),dist=40,dl=DL(div='1/8',fb=35,mix=22))),
("Techno Arp Up",POLY(o1=('sqr',45,0),f=('lp24',1500,35,55,50),e1=(1,160,0,100),e2=(1,200,0,100),arp=dict(type='up',range=2,res='1/16',gate=45),dl=DL(div='1/8',fb=40,mix=26))),
("Dark Pad",POLY(o1=('saw',50,0),o2=('tri','off',-12,6),lv=(100,70,0),f=('lp24',900,12,20,50),e2=(700,500,85,1500),ch=CH2)),
("Filter Bleep",POLY(o1=('sin',0,0),f=('lp12',3000,50,60,50),e1=(1,140,0,80),e2=(1,180,0,80),arp=dict(type='rnd',range=2,res='1/16',gate=40),dl=DL())),
("Square Stab",POLY(o1=('sqr',50,0),f=('lp24',2800,10,40,60),e1=(1,160,0,100),e2=(1,180,0,100),dl=DL(div='1/8',fb=30,mix=20))),
("Noise Sweep",POLY(o1=('noise',0,0),lv=(100,0,0),f=('bp',800,55,60,0),e1=(2000,500,50,1000),e2=(1500,400,90,1200),pt=(('lfo1','cut',30),),l1=('tri',0.2,0),ph=(0.2,80,900,60,8,50))),
("Machine Pluck",POLY(o1=('saw',50,0),f=('lp24',900,40,50,60),e1=(1,170,0,90),e2=(1,200,0,90),arp=dict(type='alt2',range=1,res='1/16',gate=50))),
("Mono Sequence",MONO(f=('lp24',800,45,50,40),e1=(1,200,10,120),e2=(1,220,85,100),arp=dict(type='up',range=2,res='1/16',gate=55),dist=10)),
]
ELECTRO=[
("Electro Lead",MONO(o1=('sqr',40,0),o2=('saw','off',0,8),lv=(100,70,0),f=('lp24',4500,15,25,60),dl=DL(div='1/8',fb=30,mix=18))),
("Pop Synth",POLY(o2=('saw','off',0,9),lv=(100,70,0),f=('lp24',3200,12,35,60),e1=(3,400,40,250),e2=(3,300,85,250),ch=CH)),
("Robot Vox",POLY(o1=('vox',20,0),f=('lp24',6000,5,0,60),e2=(5,300,90,150),pt=(('wheel','ctrl',100),),ch=CH)),
("Funk Bass",MONO(o1=('sqr',35,0),o2=('saw','off',0,0),lv=(100,70,0),f=('lp24',420,35,80,40),e1=(1,140,5,90),e2=(1,200,55,100),eq=dict(mf=(900,1.2,3)))),
("Clap Hit",POLY(o1=('noise',10,0),lv=(100,0,0),f=('bp',1500,30,0,0),e2=(1,160,0,100),eq=dict(out=8),dl=DL(div='1/16',fb=25,mix=18))),
("Space Arp",POLY(o1=('tri',30,0),o2=('saw','off',12,6),lv=(100,50,0),f=('lp24',3000,25,40,60),e1=(1,400,10,250),e2=(1,500,20,300),arp=dict(type='alt1',range=3,res='1/16',gate=55),ch=CH,dl=DL(fb=45,mix=30))),
("Glass Pad",POLY(o1=('bell',20,0),o2=('tri','off',12,6),lv=(100,40,0),f=('lp24',6000,10,10,70),e2=(700,600,85,1600),ch=CH2,dl=DL(div='1/4',fb=40,mix=26))),
("Zap Fall",MONO(o1=('saw',50,0),f=('lp24',6000,30,0,0),e2=(1,350,0,200),pt=(('eg2','pitch',-90),),dl=DL(fb=30,mix=18))),
("Electro Clav",POLY(o1=('sqr',20,0),o2=('saw','off',0,0),lv=(100,40,0),f=('lp24',1400,25,60,60),e1=(1,150,10,90),e2=(1,260,35,100),vel=70,eq=dict(hf=(4500,3)))),
("Bleep Arp",POLY(o1=('sin',0,0),o2=('tri','off',12,0),lv=(100,40,0),f=('lp24',7000,10,0,60),e2=(1,160,0,80),arp=dict(type='up',range=2,res='1/16',gate=40),dl=DL(div='1/8D',fb=45,mix=30))),
("Retro Wave Lead",MONO(o1=('saw',50,0),**dict(o2=('sqr','off',0,6),lv=(100,70,0)),f=('lp24',3500,20,30,60),l1=('tri',5.5,0),pt=(('wheel','pitch',10),('lfo1','pitch',2)),ch=CH,dl=DL())),
("Dance Stab",POLY(lv=(100,70,0),o2=('saw','off',4,6),f=('lp24',2600,15,55,50),e1=(1,240,5,140),e2=(1,280,10,140),ch=CH)),
("Digital Pluck",POLY(o1=('dig',20,0),f=('lp24',4000,15,40,60),e1=(1,200,5,120),e2=(1,350,10,150),dl=DL(div='1/8',fb=30,mix=20))),
("Wow Bass",MONO(f=('lp24',500,45,0,30),e2=(1,250,90,150),pt=(('lfo1','cut',55),),l1=('tri',2.5,1),dist=10)),
("Tri Lead",MONO(o1=('tri',25,0),f=('lp24',6000,5,10,60),l1=('tri',5.5,0),pt=(('lfo1','pitch',2),),dl=DL(fb=28,mix=16))),
("Shimmer",POLY(o1=('bell',40,0),o2=('sin','off',0,0) if False else ('tri','off',19,5),lv=(100,40,0),f=('lp24',9000,5,0,70),e2=(300,800,60,1500),pt=(('lfo2','pitch',3),),l2=('sin',4.5,0),ch=CH2,dl=DL(div='1/4D',fb=45,mix=30))),
]
BREAKS=[
("Reese Bass",UNI(mode='uni',det=18,spr=40,o1=('saw',50,-1),f=('lp24',650,25,15,40),e2=(1,250,95,150),dist=20)),
("Neuro Bass",MONO(o1=('saw',50,-1),o2=('saw','rs',5,0),lv=(100,100,0),f=('lp24',900,40,40,30),pt=(('lfo1','cut',50),),l1=('tri',3,1),dist=35,e2=(1,250,95,100))),
("Sub Bass",MONO(o1=('sin',0,-1),f=('lp24',500,0,0,70),e2=(2,300,95,150))),
("Hoover Hit",UNI(det=40,o1=('saw',50,0),f=('lp24',3000,20,30,50),e1=(1,500,40,300),e2=(1,400,60,300),pt=(('eg2','pitch',-12),),dist=20)),
("Jungle Stab",POLY(o1=('saw',50,0),o2=('saw','off',3,6),lv=(100,70,0),f=('lp24',1800,25,55,50),e1=(1,200,0,120),e2=(1,250,0,120),ch=CH)),
("Atmo Pad",POLY(o1=('saw',30,0),o2=('tri','off',7,6),lv=(100,60,0),f=('lp24',1800,15,15,50),e2=(1200,600,85,2500),ph=(0.1,60,700,45,6,40),dl=DL(div='1/4',fb=50,mix=34))),
("Slap Bass",MONO(o1=('sqr',40,0),f=('lp24',550,35,65,50),e1=(1,130,5,90),e2=(1,180,60,90),eq=dict(hf=(3500,3)))),
("Rolling Arp",POLY(o1=('saw',50,0),f=('lp24',1100,45,45,60),e1=(1,170,0,100),e2=(1,200,0,100),arp=dict(type='up',range=2,res='1/16',gate=50,swing=15),dl=DL())),
("Sci-Fi Lead",MONO(o1=('saw',50,0),o2=('saw','sync',9,0),lv=(0,100,0),f=('lp24',4500,25,30,60),e1=(3,900,30,300),pt=(('eg1','pitch2',55),('lfo2','pitch2',8)),l2=('sin',6,0),ph=(0.3,60,1000,50,6,35),dl=DL(fb=40,mix=26))),
("Wobble Bass",MONO(o1=('saw',50,-1),f=('lp24',450,45,0,20),e2=(1,250,95,150),pt=(('lfo1','cut',70),),l1=('tri',3.5,1),dist=15)),
("Dark Stab",POLY(o1=('sqr',50,0),o2=('saw','off',-12,6),lv=(100,70,0),f=('lp24',1000,30,55,40),e1=(1,260,0,150),e2=(1,300,0,160),dl=DL(div='1/4D',fb=45,mix=30))),
("Bell Break",POLY(o1=('bell',60,0),f=('lp24',8000,5,0,70),e2=(1,1200,0,800),dl=DL(div='1/8D',fb=45,mix=30))),
("Break Zap",POLY(o1=('saw',50,0),o2=('saw','sync',0,0),lv=(0,100,0),f=('lp24',6000,20,0,0),e2=(1,300,0,180),pt=(('eg2','pitch2',80),))),
("Rain Pad",POLY(o1=('tri',30,0),o2=('noise_placeholder','off',0,0) if False else ('tri','off',12,6),lv=(100,40,12),f=('lp24',3500,10,20,60),e2=(1000,600,85,2200),pt=(('lfo2','pan',60),),l2=('sh',3,0),dl=DL(div='1/4',fb=45,mix=30))),
("Pitch Drop",POLY(o1=('sin',0,0),f=('lp24',9000,0,0,0),e2=(1,500,0,250),pt=(('eg2','pitch',-60),),eq=dict(out=6))),
("Dub Siren",MONO(o1=('sqr',50,0),f=('lp24',3500,25,0,50),pt=(('lfo1','pitch',55),),l1=('tri',1.2,1),dl=DL(div='1/4D',fb=65,mix=40,damp=3500))),
]
HIPHOP=[
("Smooth E.Piano",POLY(o1=('ep',30,0),f=('lp24',5000,5,25,70),e1=(1,600,15,300),e2=(1,1800,0,300),vel=70,pt=(('lfo1','amp',15),),l1=('tri',4.5,0),ch=CH)),
("Lowrider Bass",MONO(o1=('sin',0,0),o2=('saw','off',-12,0),lv=(100,35,0),f=('lp24',600,10,20,50),e2=(2,300,90,200),dist=10)),
("Rhodes Chords",POLY(o1=('ep',60,0),f=('lp24',4000,5,20,70),e1=(1,500,10,300),e2=(1,2000,0,400),vel=75,ch=CH,dl=DL(div='1/8',fb=25,mix=15))),
("Clav Funk",POLY(o1=('sqr',20,0),o2=('saw','off',0,0),lv=(100,35,0),f=('lp24',1500,22,60,60),e1=(1,150,10,90),e2=(1,300,40,100),vel=70,eq=dict(hf=(4500,2)))),
("Dirty Organ",POLY(o1=('org',20,0),f=('lp24',6000,5,0,60),e2=(2,100,100,90),vel=10,pt=(('lfo2','pitch',1),),l2=('sin',6,0),dist=25,ph=(0.8,40,1200,20,4,30))),
("Soul Strings",POLY(o2=('saw','off',0,9),lv=(100,70,0),f=('lp24',3200,6,10,60),e2=(250,400,90,500),ch=CH2)),
("Sine Sub",MONO(o1=('sin',0,-1),f=('lp24',400,0,0,70),e2=(2,300,95,180))),
("Talk Lead",MONO(o1=('vox',50,0),f=('lp24',5000,10,0,60),l1=('tri',5,0),pt=(('wheel','ctrl',100),('lfo1','pitch',2)),dl=DL(fb=25,mix=15))),
("Pluck Keys",POLY(o1=('tri',30,0),o2=('sqr','off',0,6),lv=(100,35,0),f=('lp24',1800,10,40,60),e1=(1,260,5,140),e2=(1,600,0,200))),
("Vinyl Pad",POLY(o1=('saw',50,0),o2=('tri','off',0,6),lv=(100,60,6),f=('lp24',1400,8,10,50),e2=(500,500,85,1000),ch=CH2,eq=dict(hf=(5000,-4)))),
("Brass Hit",POLY(o2=('saw','off',0,9),lv=(100,70,0),f=('lp24',1400,10,55,50),e1=(25,350,40,200),e2=(15,300,0,150),vel=65,ch=CH)),
("Warm Lead",MONO(o1=('saw',50,0),o2=('tri','off',0,6),lv=(100,60,0),f=('lp24',1800,10,20,60),l1=('tri',5.2,0),pt=(('lfo1','pitch',2),),dl=DL(fb=25,mix=14))),
("Bell Pluck",POLY(o1=('bell',30,0),f=('lp24',6000,5,10,70),e2=(1,1500,0,600),dl=DL(div='1/8',fb=30,mix=20))),
("Mellow Pad",POLY(o1=('tri',30,0),o2=('saw','off',0,7),lv=(100,40,0),f=('lp24',1500,6,10,60),e2=(700,500,85,1400),ch=CH2)),
("Sine Whistle",MONO(glide=2.5,o1=('sin',0,1),f=('lp24',9000,0,0,50),l1=('tri',5,0),pt=(('wheel','pitch',10),('lfo1','pitch',2)),dl=DL(fb=30,mix=18))),
("Wah Clav",POLY(o1=('sqr',25,0),f=('bp',1200,40,0,0),pt=(('eg1','cut',60),),e1=(1,180,5,100),e2=(1,350,30,120),vel=75)),
]
VINTAGE=[
("Analog Brass",POLY(o2=('saw','off',0,9),lv=(100,70,0),f=('lp24',1500,10,55,50),e1=(45,500,55,200),e2=(30,300,90,180),vel=55,ch=CH)),
("Poly Strings",POLY(o2=('saw','off',0,9),lv=(100,70,0),f=('lp24',3500,5,10,60),e2=(300,400,90,500),ch=CH2,spr=90)),
("Pulse Pad",POLY(o1=('sqr',50,0),o2=('sqr','off',0,8),lv=(100,70,0),f=('lp24',2200,10,15,50),e2=(500,500,85,900),pt=(('lfo2','ctrl',45),),l2=('sin',0.7,0),ch=CH)),
("Fat Poly",POLY(lv=(100,70,0),o2=('saw','off',0,14),f=('lp24',3000,15,30,50),e1=(5,500,40,250),e2=(4,350,80,250),ch=CH)),
("Moog Bass",MONO(o1=('saw',50,0),o2=('sqr','off',-12,3),lv=(100,100,0),f=('lp24',500,30,60,40),e1=(1,260,15,140),e2=(1,260,85,120))),
("Classic Sync Lead",MONO(o1=('saw',50,0),o2=('saw','sync',7,0),lv=(0,100,0),f=('lp24',5000,15,20,60),e1=(2,600,40,250),pt=(('eg1','pitch2',35),('wheel','pitch2',20)))),
("PWM Strings",POLY(o1=('sqr',50,0),o2=('saw','off',0,6),lv=(100,60,0),f=('lp24',3500,5,10,60),pt=(('lfo2','ctrl',40),),l2=('sin',0.8,0),e2=(250,400,90,500),ch=CH2)),
("Choir",POLY(o1=('vox',20,0),f=('lp24',6000,5,0,60),e2=(200,400,90,600),pt=(('lfo2','ctrl',25),),l2=('sin',0.3,0),ch=CH2,dl=DL(div='1/4',fb=35,mix=22))),
("Full Organ",POLY(o1=('org',60,0),f=('lp24',9000,0,0,50),e2=(2,100,100,100),vel=10,ph=(0.8,40,1200,20,4,30))),
("Vintage E.Piano",POLY(o1=('ep',50,0),f=('lp24',4500,5,25,70),e1=(1,500,15,300),e2=(1,1800,0,350),vel=70,pt=(('lfo1','amp',12),),l1=('tri',4.5,0),ch=CH)),
("Clav",POLY(o1=('sqr',18,0),o2=('sqr','off',0,3),lv=(100,70,0),f=('lp24',1400,20,60,60),e1=(1,150,10,90),e2=(1,300,45,100),vel=70,eq=dict(hf=(4500,2)))),
("Harpsichord",POLY(o1=('sqr',15,0),o2=('sqr','off',12,2),lv=(100,60,0),f=('lp24',2800,10,55,60),e1=(1,150,10,80),e2=(1,600,0,120),eq=dict(hf=(5000,2)))),
("Flute",MONO(glide=1.5,o1=('tri',20,0),o2=('sin','off',0,0) if False else ('tri','off',12,0),lv=(100,30,5),f=('lp24',2400,5,20,60),e2=(40,300,85,150),l1=('tri',5,0),pt=(('wheel','pitch',20),('lfo1','pitch',2)))),
("Sweep Pad",POLY(o2=('saw','off',0,9),lv=(100,70,0),f=('lp24',1800,35,25,50),e2=(700,500,85,1200),pt=(('lfo2','cut',40),),l2=('sin',0.12,0),ph=(0.15,60,800,50,6,40),ch=CH2)),
("Brass Stab",POLY(o2=('saw','off',0,9),lv=(100,70,0),f=('lp24',1100,15,70,50),e1=(2,220,10,120),e2=(2,260,35,140),vel=60,ch=CH,eq=dict(mf=(2200,1.0,3)))),
("Mellow Solo",MONO(o1=('tri',30,0),o2=('saw','off',0,6),lv=(100,50,0),f=('lp24',1600,8,20,60),l1=('tri',5.2,0),pt=(('lfo1','pitch',2),),dl=DL(fb=25,mix=14))),
]
LEADARP=[
("Mini Lead",MONO(o1=('saw',50,0),o2=('saw','off',0,8),lv=(100,100,0),f=('lp24',3500,18,25,60),pt=(('wheel','pitch',10),))),
("Square Lead",MONO(o1=('sqr',40,0),o2=('sqr','off',0,6),lv=(100,70,0),f=('lp24',3500,15,20,60),dl=DL(fb=28,mix=16))),
("Screamer",MONO(o1=('saw',50,0),o2=('saw','sync',12,0),lv=(0,100,0),f=('lp24',8000,35,20,60),e1=(2,500,60,250),pt=(('eg1','pitch2',30),))),
("Whistle Lead",MONO(glide=3,o1=('sin',0,1),f=('lp24',9000,0,0,60),l1=('tri',5.5,0),pt=(('lfo1','pitch',2),('wheel','pitch',12)))),
("Unison Fat Lead",UNI(det=26,o1=('saw',60,0),f=('lp24',5000,15,20,60),ch=CH,dl=DL())),
("Octave Lead",MONO(o1=('saw',50,0),o2=('saw','off',12,0),lv=(100,100,0),f=('lp24',5500,18,20,60))),
("Chip Pulse",MONO(o1=('sqr',25,0),f=('lp24',9000,0,0,50),e2=(1,200,70,80))),
("Arp Up Saw",POLY(o1=('saw',50,0),f=('lp24',2500,25,45,60),e1=(1,250,10,150),e2=(1,300,20,150),arp=dict(type='up',range=2,res='1/16',gate=55),dl=DL())),
("Arp Down Pluck",POLY(o1=('tri',40,0),o2=('sqr','off',0,5),lv=(100,40,0),f=('lp24',2200,15,45,60),e1=(1,220,5,120),e2=(1,400,0,150),arp=dict(type='down',range=2,res='1/8',gate=60),dl=DL(fb=40,mix=26))),
("Arp Random Digi",POLY(o1=('dig',50,0),f=('lp24',4000,20,30,60),e2=(1,300,10,150),arp=dict(type='rnd',range=3,res='1/16',gate=45),dl=DL())),
("Alt Arp Bell",POLY(o1=('bell',30,0),f=('lp24',8000,5,0,70),e2=(1,900,0,600),arp=dict(type='alt2',range=2,res='1/8',gate=60),ch=CH,dl=DL(fb=45,mix=30))),
("Trig Chord Arp",POLY(o2=('saw','off',0,9),lv=(100,70,0),f=('lp24',2800,12,40,60),e1=(1,200,5,120),e2=(1,250,10,120),arp=dict(type='trig',res='1/8',gate=40),dl=DL())),
("Swing Arp",POLY(o1=('sqr',40,0),f=('lp24',1800,30,50,60),e1=(1,180,5,100),e2=(1,220,10,100),arp=dict(type='up',range=2,res='1/16',gate=50,swing=30),dl=DL())),
("Long Range Arp",POLY(o1=('saw',50,0),f=('lp24',2200,20,40,60),e1=(1,220,5,130),e2=(1,260,15,130),arp=dict(type='alt1',range=4,res='1/16',gate=50),dl=DL(fb=40,mix=26))),
("Latch Arp Pad",POLY(o2=('saw','off',0,9),lv=(100,70,0),f=('lp24',3000,10,20,60),e2=(10,300,70,300),arp=dict(type='up',range=2,res='1/8',gate=80,latch=1),ch=CH,dl=DL(fb=40,mix=28))),
("Glide Solo",MONO(glide=4,o1=('saw',50,0),o2=('saw','off',0,8),lv=(100,80,0),f=('lp24',2800,20,25,60),l1=('tri',5.5,0),pt=(('lfo1','pitch',3),))),
]
VOXPAD=[
("Ah Choir",POLY(o1=('vox',0,0),f=('lp24',7000,3,0,60),e2=(300,400,90,700),ch=CH2,dl=DL(div='1/4',fb=35,mix=24))),
("Oh Choir",POLY(o1=('vox',35,0),f=('lp24',7000,3,0,60),e2=(300,400,90,700),ch=CH2)),
("Oo Choir",POLY(o1=('vox',70,0),f=('lp24',6000,3,0,60),e2=(400,400,90,800),ch=CH2)),
("Ee Choir",POLY(o1=('vox',100,0),f=('lp24',7500,3,0,60),e2=(300,400,90,700),ch=CH2)),
("Moving Vowel",POLY(o1=('vox',50,0),f=('lp24',7000,3,0,60),pt=(('lfo2','ctrl',80),),l2=('sin',0.3,0),e2=(500,400,90,900),ch=CH2,dl=DL(div='1/4',fb=35,mix=24))),
("Vox Lead",MONO(o1=('vox',30,0),f=('lp24',6000,5,0,60),l1=('tri',5,0),pt=(('lfo1','pitch',2),('wheel','ctrl',100)),dl=DL(fb=28,mix=16))),
("Digi Choir",POLY(o1=('dig',70,0),o2=('tri','off',0,6),lv=(100,40,0),f=('lp24',4000,8,10,60),e2=(500,500,85,1000),ch=CH2)),
("Space Voices",POLY(o1=('vox',50,0),o2=('vox','off',12,0) if False else ('tri','off',12,6),lv=(100,35,0),f=('lp24',6000,5,0,60),e2=(1200,600,85,2500),pt=(('lfo2','pan',60),),l2=('sin',0.2,0),ph=(0.1,60,700,40,6,35),dl=DL(div='1/2',fb=50,mix=34))),
("Breathy Pad",POLY(o1=('vox',20,0),lv=(100,0,14),f=('lp24',5000,8,10,60),e2=(900,500,85,1800),ch=CH2)),
("Organ Voices",POLY(o1=('org',100,0),o2=('vox','off',0,0) if False else ('tri','off',12,0),lv=(100,30,0),f=('lp24',8000,2,0,60),e2=(30,300,95,500),ch=CH2)),
("Ghost Choir",POLY(o1=('vox',60,0),f=('lp24',3000,25,0,60),pt=(('lfo2','cut',40),),l2=('sin',0.15,0),e2=(1500,600,85,3000),dl=DL(div='1/2',fb=55,mix=40,damp=3500))),
("Bell Voices",POLY(o1=('bell',60,0),o2=('tri','off',12,6),lv=(100,25,0),f=('lp24',7000,5,0,60),e2=(10,2000,50,2000),ch=CH2,dl=DL(div='1/4',fb=40,mix=28))),
("Vowel Arp",POLY(o1=('vox',50,0),f=('lp24',6000,5,0,60),pt=(('lfo2','ctrl',90),),l2=('saw',2,0),e2=(1,250,20,150),arp=dict(type='up',range=2,res='1/8',gate=55),dl=DL())),
("Vox Hit",POLY(o1=('vox',0,0),f=('lp24',5000,5,40,60),e1=(1,300,10,150),e2=(5,350,10,200),dl=DL(fb=30,mix=18))),
("Warm Aahs",POLY(o1=('vox',10,0),o2=('saw','off',0,7),lv=(100,40,0),f=('lp24',3500,6,10,60),e2=(400,500,90,900),ch=CH2)),
("Cosmic Choir",POLY(o1=('vox',80,0),o2=('tri','off',7,6),lv=(100,40,0),f=('lp24',5000,12,20,60),e2=(1800,600,85,3500),ph=(0.08,70,600,55,8,45),ch=CH2,dl=DL(div='1/2',fb=55,mix=38))),
]
BANKS=[("Trance",TRANCE),("Techno",TECHNO),("Electro",ELECTRO),("Breaks",BREAKS),("HipHop",HIPHOP),("Vintage",VINTAGE),("LeadArp",LEADARP),("VoxPad",VOXPAD)]
names=[n for _,i in BANKS for n,_ in i]; assert len(set(names))==len(names),[n for n in names if names.count(n)>1]
if __name__=="__main__": print(sum(len(i) for _,i in BANKS),[len(i) for _,i in BANKS])

# ---- v1.1.0: flanger / reverb (incl. shimmer) layered onto selected programs ----
def _fl(d,rate,depth,delay,fb,spread,mix): d.update(kFlOn=1,kFlRate=rate,kFlDepth=depth,kFlDelay=delay,kFlFeedback=fb,kFlSpread=spread,kFlMix=mix)
_RT={'room':0,'hall':1,'plate':2,'shim':3}; _SP={12:0,7:1,19:2,24:3}
def _rv(d,t,size,decay,pre,damp,mix,shim=60,pitch=12): d.update(kRvOn=1,kRvType=_RT[t],kRvSize=size,kRvDecay=decay,kRvPreDelay=pre,kRvDamp=damp,kRvMix=mix,kRvShimmer=shim,kRvShimPitch=_SP[pitch])
_FX={
 ('Trance','Sweep Lead'):[('fl',0.3,70,2.5,55,60,45)],
 ('Trance','Trance Pad'):[('fl',0.12,60,4.0,45,70,40)],
 ('Trance','Dream Pad'):[('rv','shim',80,6.0,25,7000,45,65,12)],
 ('Trance','Epic Chords'):[('rv','hall',75,3.2,20,6500,28)],
 ('Trance','Trance Gate Pad'):[('rv','plate',55,1.8,10,8000,25)],
 ('Techno','Noise Sweep'):[('fl',0.08,90,1.5,70,50,60)],
 ('Techno','Dark Pad'):[('fl',0.1,55,5.0,-40,70,35),('rv','hall',70,4.0,30,4500,30)],
 ('Techno','Dub Chord'):[('rv','plate',60,2.4,12,5000,32)],
 ('Electro','Space Arp'):[('fl',0.2,65,3.0,50,60,35),('rv','hall',65,2.8,20,7000,22)],
 ('Electro','Glass Pad'):[('rv','shim',85,7.0,30,9000,45,55,19)],
 ('Electro','Shimmer'):[('rv','shim',90,9.0,35,8000,55,75,12)],
 ('Breaks','Atmo Pad'):[('fl',0.15,60,3.5,40,70,30),('rv','hall',80,4.5,35,5500,30)],
 ('Breaks','Rain Pad'):[('rv','hall',85,5.0,40,6000,38)],
 ('Breaks','Bell Break'):[('rv','plate',60,2.2,12,9000,28)],
 ('HipHop','Smooth E.Piano'):[('rv','room',45,1.2,8,5500,22)],
 ('HipHop','Rhodes Chords'):[('rv','plate',55,1.8,10,6500,26)],
 ('HipHop','Vinyl Pad'):[('fl',0.1,50,4.0,35,60,30)],
 ('HipHop','Mellow Pad'):[('rv','hall',70,3.5,20,4800,30)],
 ('HipHop','Bell Pluck'):[('rv','shim',70,5.0,20,8500,35,45,12)],
 ('Vintage','Poly Strings'):[('rv','hall',65,2.8,18,6000,24)],
 ('Vintage','Sweep Pad'):[('fl',0.18,75,3.0,55,60,45)],
 ('Vintage','Choir'):[('rv','hall',75,3.6,22,5500,30)],
 ('Vintage','Harpsichord'):[('rv','room',50,1.4,6,7500,22)],
 ('Vintage','Flute'):[('rv','room',55,1.6,8,6500,24)],
 ('LeadArp','Mini Lead'):[('rv','room',40,1.1,5,7000,15)],
 ('LeadArp','Arp Up Saw'):[('fl',0.25,60,2.0,45,60,30)],
 ('LeadArp','Alt Arp Bell'):[('rv','shim',70,5.0,20,9000,32,40,12)],
 ('LeadArp','Latch Arp Pad'):[('rv','shim',85,7.0,28,7500,40,55,19)],
 ('VoxPad','Ah Choir'):[('rv','hall',78,4.0,25,5500,32)],
 ('VoxPad','Breathy Pad'):[('rv','hall',72,3.4,22,5200,30)],
 ('VoxPad','Space Voices'):[('fl',0.12,65,4.0,40,70,30),('rv','hall',80,5.0,30,6500,34)],
 ('VoxPad','Ghost Choir'):[('rv','shim',85,8.0,30,6500,45,65,12)],
 ('VoxPad','Warm Aahs'):[('rv','hall',70,3.0,20,5000,28)],
 ('VoxPad','Cosmic Choir'):[('rv','shim',90,9.0,35,7000,50,70,19)],
}
_n=0
for _b,_items in BANKS:
    for _nm,_d in _items:
        for _f in _FX.get((_b,_nm),[]):
            (_fl if _f[0]=='fl' else _rv)(_d,*_f[1:]); _n+=1
assert _n>=len(_FX), (_n,len(_FX))

# ---- v1.2.0: fold chorus / phaser / flanger into the single Mod FX slot (priority flanger > phaser > chorus) ----
import math as _m
def _fold(d):
    t=None
    if d.get('kFlOn'):
        t=3; v=dict(kMfRate=d['kFlRate'],kMfDepth=d['kFlDepth'],kMfFeedback=d['kFlFeedback'],kMfMix=d['kFlMix'],kMfSpread=d['kFlSpread'],
                    kMfTone=100*_m.log(d['kFlDelay']/0.2)/_m.log(50))
    elif d.get('kPhOn'):
        t=2; v=dict(kMfRate=d['kPhRate'],kMfDepth=d['kPhDepth'],kMfFeedback=d['kPhFeedback'],kMfMix=d['kPhMix'],kMfStages=d['kPhStages'],
                    kMfTone=100*_m.log(d['kPhCenter']/100)/_m.log(50))
    elif d.get('kChOn'):
        t=1; v=dict(kMfRate=d['kChSpeed'],kMfDepth=d['kChDepth'],kMfFeedback=d['kChIntensity'],kMfMix=d['kChMix'],kMfSpread=d['kChSpread'])
    for k in [k for k in d if k[:3] in ('kCh','kPh','kFl')]: del d[k]
    if t:
        d['kMfType']=t; d.update({k:round(x,2) for k,x in v.items()})
for _b,_items in BANKS:
    for _nm,_d in _items: _fold(_d)
