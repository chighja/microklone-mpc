from spec import mk, _rv, _fold, DIV
def D(**k): return dict(**k)
def V(**kw):
    rv=kw.pop('rv',None); d=mk(**kw)
    if rv: _rv(d,*rv)
    return d
CHS=(0.3,40,70,30,40); CHW=(0.5,60,85,35,55); CHL=(0.15,30,60,25,35)
LOFI=[
("Dusty Rhodes",V(o1=('ep',40,0),o2=('sin' if False else 'tri','off',12,0),lv=(100,18,2),f=('lp12',2600,6,25,40),e1=(3,500,10,300),e2=(4,900,55,350),l2=('sin',4.5,0),pt=(('lfo2','amp',12),),det=8,wheel=30,ch=CHL,dl=dict(t=260,fb=22,mix=16),rv=('room',45,1.4,10,5000,22),vol=-6)),
("Tape Keys",V(o1=('ep',55,0),o2=('tri','off',0,6),lv=(100,35,0),f=('lp12',2200,8,30,45),e1=(2,420,0,250),e2=(3,1100,40,400),l1=('sin' if False else 'tri',0.7,0),pt=(('lfo1','pitch',5),),ch=CHW,dl=dict(t=330,fb=28,mix=18),rv=('plate',50,1.8,12,4800,24))),
("Rainy Window Pad",V(o1=('saw',50,0),o2=('saw','off',0,9),lv=(100,85,0),f=('lp24',1300,10,12,35),e1=(900,1200,60,900),e2=(1100,800,85,1800),l1=('tri',0.12,0),pt=(('lfo1','cut',18),),ch=CHW,rv=('hall',80,4.8,30,3800,38),dl=dict(t=420,fb=30,mix=18))),
("Cassette Wobble Lead",V(mode='mono',glide=0.5,trig='single',o1=('tri',50,0),o2=('sqr','off',-12,5),lv=(100,40,0),f=('lp12',3000,12,20,55),e1=(5,350,30,200),e2=(8,400,80,260),l1=('tri',0.6,0),pt=(('lfo1','pitch',10),('wheel','pitch',8)),dl=dict(div='1/8D',fb=34,mix=20),rv=('room',40,1.2,8,5000,16))),
("Vinyl Crackle Bell",V(o1=('bell',40,0),o2=('sin' if False else 'tri','off',12,0),lv=(100,20,7),f=('lp12',4200,10,15,50),e1=(2,700,0,300),e2=(2,1800,0,1200),rv=('plate',60,2.6,12,4500,30),dl=dict(t=380,fb=30,mix=18),ch=CHL)),
("Sleepy Piano",V(o1=('ep',75,0),o2=('tri','off',0,3),lv=(100,25,3),f=('lp12',2000,5,28,40),e1=(2,380,0,200),e2=(2,1300,25,450),det=6,rv=('room',55,1.6,10,4500,24),ch=CHL)),
("Mellow Organ",V(o1=('org',30,0),o2=('sin' if False else 'tri','off',12,0),lv=(100,40,0),f=('lp12',2100,5,0,30),e1=(2,200,100,200),e2=(8,300,100,260),ch=CHW,rv=('room',50,1.5,8,4500,20))),
("Study Beats Bass",V(mode='mono',glide=0.3,trig='single',o1=('tri',50,-1),o2=('sqr','off',-12,0),lv=(100,25,0),f=('lp12',650,10,35,30),e1=(2,260,10,150),e2=(3,500,80,160),pt=(('wheel','cut',20),))),
("Warm Sine Sub",V(mode='mono',glide=0.2,trig='single',o1=('sin',50,-1),o2=('tri','off',-12,0),lv=(100,25,0),f=('lp12',500,0,0,20),e1=(2,200,100,150),e2=(5,300,95,200))),
("Jazz Hop Keys",V(o1=('ep',20,0),o2=('sin' if False else 'tri','off',12,2),lv=(100,28,0),f=('lp12',2800,5,32,45),e1=(2,520,0,250),e2=(3,1000,45,400),l2=('sin',5.2,0),pt=(('lfo2','amp',8),),ch=CHL,rv=('plate',48,1.6,10,5200,22))),
("Lofi Guitar Pluck",V(o1=('tri',50,0),o2=('sqr','off',12,0),lv=(100,35,0),f=('lp12',3200,12,40,60),e1=(1,260,0,140),e2=(1,700,0,260),dl=dict(t=300,fb=26,mix=16),rv=('room',45,1.3,8,5500,18))),
("Muffled Pluck",V(o1=('sqr',30,0),o2=('saw','off',0,6),lv=(100,40,0),f=('lp24',1500,8,45,50),e1=(1,220,0,120),e2=(1,620,0,220),ch=CHL,dl=dict(div='1/8',fb=32,mix=18))),
("Late Night Pad",V(o1=('saw',50,0),o2=('tri','off',0,7),lv=(100,70,0),f=('lp12',1800,8,10,35),e1=(800,900,70,900),e2=(900,700,90,1600),ph=(0.12,55,700,40,4,35),rv=('hall',78,4.4,28,4200,34),dl=dict(t=450,fb=32,mix=16))),
("Hazy Strings",V(o1=('saw',60,0),o2=('saw','off',0,12),lv=(100,100,0),f=('lp24',2000,6,8,40),e1=(500,600,80,700),e2=(550,500,90,1100),ch=CHW,rv=('hall',70,3.6,22,4800,28))),
("Detuned Music Box",V(o1=('bell',60,0),o2=('tri','off',12,14),lv=(100,40,0),f=('lp12',5200,5,10,60),e1=(2,500,0,300),e2=(2,1600,0,900),l1=('tri',0.4,0),pt=(('lfo1','pitch',6),),rv=('plate',55,2.2,12,5000,28),dl=dict(t=360,fb=30,mix=18))),
("Dreamy Vox Pad",V(o1=('vox',30,0),o2=('tri','off',0,8),lv=(100,40,0),f=('lp12',3500,6,10,40),e1=(700,800,80,800),e2=(800,600,90,1500),l1=('tri',0.3,0),pt=(('lfo1','ctrl' if False else 'noise',0),),ch=CHW,rv=('shim',80,5.5,25,5500,32,40,12))),
("Slow Wah Keys",V(o1=('ep',45,0),o2=('tri','off',12,0),lv=(100,25,0),f=('lp12',1400,22,12,40),e1=(3,600,20,300),e2=(4,1000,60,400),l1=('tri',0.5,1),pt=(('lfo1','cut',45),),ch=CHL,rv=('room',45,1.4,8,5000,18))),
("Bedroom Chords",V(o1=('sqr',40,0),o2=('saw','off',0,8),lv=(80,70,0),f=('lp12',2400,8,15,40),e1=(8,700,30,400),e2=(12,800,70,600),ch=CHW,dl=dict(t=300,fb=26,mix=14),rv=('room',50,1.5,8,5000,20))),
("Chill Flute",V(o1=('tri',50,0),o2=('sin' if False else 'tri','off',12,0),lv=(100,15,4),f=('lp12',3600,4,12,60),e1=(40,300,60,200),e2=(60,400,85,260),l1=('tri',5.0,0),pt=(('wheel','pitch',10),('lfo1','pitch',2)),rv=('room',55,1.8,10,5500,22),dl=dict(div='1/8D',fb=30,mix=16))),
("Nostalgia Pad",V(o1=('saw',50,0),o2=('sqr','off',0,6),lv=(100,60,0),f=('lp24',1700,8,15,38),e1=(1000,1200,60,1000),e2=(1200,800,88,2200),l2=('sin',0.2,0),pt=(('lfo2','cut',14),),ch=CHW,rv=('hall',82,5.2,32,3600,36))),
("Pillow Pad",V(o1=('tri',50,0),o2=('sin' if False else 'tri','off',12,5),lv=(100,50,0),f=('lp12',1500,2,5,30),e1=(1200,900,90,1200),e2=(1400,700,100,2400),ch=CHL,rv=('hall',85,5.8,35,3400,40))),
("Coffee Shop Bell",V(o1=('bell',20,0),o2=('tri','off',7,0),lv=(100,25,0),f=('lp12',4800,4,8,55),e1=(2,500,0,300),e2=(2,1400,0,800),rv=('plate',55,2.0,10,5500,26),dl=dict(t=340,fb=26,mix=14))),
("Mono Lead Soft",V(mode='mono',glide=0.8,trig='single',o1=('sin',50,0),o2=('tri','off',0,6),lv=(100,35,0),f=('lp12',3400,4,15,50),e1=(6,300,60,200),e2=(10,400,85,280),l1=('tri',5.2,0),pt=(('wheel','pitch',9),),dl=dict(div='1/8D',fb=36,mix=22),rv=('room',45,1.5,8,5000,20))),
("Lofi Arp",V(o1=('tri',50,0),o2=('sqr','off',12,0),lv=(100,30,0),f=('lp12',2600,10,35,50),e1=(1,240,0,120),e2=(1,520,0,200),arp=dict(type='up',range=2,res='1/8',gate=55,swing=22),dl=dict(div='1/8D',fb=34,mix=20),ch=CHL,rv=('room',45,1.4,8,5000,18))),
("Tape Drift Pad",V(o1=('saw',50,0),o2=('saw','off',0,10),lv=(100,80,0),f=('lp24',1600,8,10,35),e1=(900,1000,70,900),e2=(1000,800,90,1800),l1=('tri',0.35,0),l2=('sin',0.18,0),pt=(('lfo1','pitch',14),('lfo2','cut',16)),ch=CHW,rv=('hall',75,4.5,28,3800,34))),
# ---- synthwave ----
("Neon Supersaw Lead",V(mode='uni',trig='single',det=28,spr=85,o1=('saw',60,0),o2=('saw','off',0,10),lv=(100,85,0),f=('lp24',5600,12,25,60),e1=(3,380,30,200),e2=(5,300,90,260),l1=('tri',5.4,0),pt=(('wheel','pitch',10),),ch=CHW,dl=dict(div='1/8D',fb=34,mix=24),rv=('hall',72,3.2,20,7000,24))),
("Outrun Bass",V(mode='mono',glide=0.2,trig='single',o1=('saw',50,-1),o2=('sqr','off',0,6),lv=(100,70,0),f=('lp24',800,22,55,55),e1=(2,240,10,120),e2=(2,260,85,120),pt=(('wheel','cut',20),),eq=dict(lf=(80,3)))),
("Retro Pulse Bass",V(mode='mono',glide=0.0,trig='single',o1=('sqr',25,-1),o2=('saw','off',-12,0),lv=(100,45,0),f=('lp24',900,18,45,50),e1=(2,200,0,100),e2=(2,320,80,110))),
("Gated Arp",V(o1=('saw',50,0),o2=('saw','off',0,8),lv=(100,70,0),f=('lp24',3200,14,30,55),e1=(2,260,0,150),e2=(2,260,60,180),arp=dict(type='up',range=2,res='1/16',gate=45),dl=dict(div='1/8D',fb=38,mix=26),rv=('plate',50,1.8,10,7000,20),ch=CHL)),
("Miami Brass",V(o1=('saw',50,0),o2=('saw','off',0,9),lv=(100,100,0),f=('lp24',1100,8,55,50),e1=(35,420,55,200),e2=(25,300,90,200),ch=CHW,rv=('hall',55,2.2,14,6500,20))),
("Night Drive Pad",V(o1=('saw',50,0),o2=('saw','off',0,14),lv=(100,100,0),f=('lp24',2600,10,10,40),e1=(700,800,70,900),e2=(800,600,90,1600),l1=('tri',0.15,0),pt=(('lfo1','cut',12),),ch=CHW,rv=('hall',82,4.6,26,6500,32),dl=dict(div='1/4',fb=32,mix=18))),
("Sunset Strings",V(o1=('saw',70,0),o2=('tri','off',0,10),lv=(100,70,0),f=('lp24',3000,6,8,40),e1=(500,700,80,700),e2=(600,500,95,1200),ch=CHW,rv=('hall',75,3.8,22,6500,30))),
("Laser Pluck",V(o1=('saw',50,0),o2=('saw','sync',7,0),lv=(100,70,0),f=('lp24',3600,16,40,60),e1=(1,180,0,100),e2=(1,360,0,200),dl=dict(div='1/8D',fb=34,mix=24),rv=('plate',45,1.5,8,7500,18))),
("Chrome Lead",V(mode='mono',glide=0.4,trig='single',o1=('saw',50,0),o2=('saw','sync',5,0),lv=(100,75,0),f=('lp24',4500,14,25,60),e1=(3,300,40,180),e2=(4,300,90,200),l1=('tri',5.5,0),pt=(('wheel','pitch',10),('lfo1','pitch',1)),dl=dict(div='1/8D',fb=36,mix=24),rv=('hall',60,2.6,16,7000,20))),
("Dark Wave Bass",V(mode='mono',glide=0.3,trig='single',o1=('saw',50,-1),o2=('saw','off',-12,7),lv=(100,60,0),f=('lp24',650,26,50,45),e1=(2,320,5,140),e2=(3,400,80,150),eq=dict(lf=(70,3)))),
("Vice Arp",V(o1=('sqr',45,0),o2=('saw','off',0,6),lv=(100,60,0),f=('lp24',3800,14,30,55),e1=(1,220,0,120),e2=(1,300,40,160),arp=dict(type='alt1',range=2,res='1/16',gate=55,swing=0),dl=dict(div='1/8D',fb=36,mix=26),ch=CHL,rv=('plate',50,1.8,10,7000,20))),
("Pulse Width Pad",V(o1=('sqr',50,0),o2=('sqr','off',0,8),lv=(100,80,0),f=('lp24',2400,8,12,40),e1=(600,800,70,800),e2=(700,600,90,1400),l1=('tri',0.4,0),pt=(('lfo1','ctrl',40),),ch=CHW,rv=('hall',72,3.8,22,6000,30))),
("Analog Stab",V(o1=('saw',50,0),o2=('saw','off',7,6),lv=(100,85,0),f=('lp24',1500,10,60,50),e1=(1,280,0,140),e2=(1,360,0,200),ch=CHL,dl=dict(div='1/8D',fb=30,mix=22),rv=('plate',50,1.8,10,7000,18))),
("Gated Pad",V(o1=('saw',50,0),o2=('saw','off',0,10),lv=(100,90,0),f=('lp24',2800,8,10,40),e1=(6,300,80,200),e2=(6,300,90,200),arp=dict(type='trig',range=1,res='1/16',gate=40),ch=CHW,dl=dict(div='1/8D',fb=38,mix=26),rv=('hall',65,2.8,18,6500,24))),
("Hotline Lead",V(mode='uni',trig='single',det=18,spr=70,o1=('saw',50,0),o2=('sqr','off',12,0),lv=(100,45,0),f=('lp24',4200,16,35,60),e1=(3,320,40,180),e2=(4,300,90,220),l1=('tri',5.6,0),pt=(('wheel','pitch',10),),dl=dict(div='1/8D',fb=36,mix=26),rv=('plate',55,2.0,12,7000,22))),
("Grid Runner Arp",V(o1=('saw',50,0),o2=('tri','off',12,0),lv=(100,45,0),f=('lp24',3400,16,45,60),e1=(1,200,0,110),e2=(1,260,0,160),arp=dict(type='rnd',range=3,res='1/16',gate=50),dl=dict(div='1/8D',fb=40,mix=28),rv=('plate',50,1.8,10,7500,20))),
("Digital Bells 84",V(o1=('bell',70,0),o2=('dig' if False else 'tri','off',19,0),lv=(100,25,0),f=('lp12',6500,4,10,60),e1=(2,500,0,300),e2=(2,1800,0,1100),rv=('shim',70,4.5,18,8000,28,35,12),dl=dict(div='1/8D',fb=34,mix=20))),
("Dream Drive Sub Pad",V(o1=('tri',50,0),o2=('saw','off',-12,7),lv=(100,70,0),f=('lp24',1400,8,10,35),e1=(900,900,80,900),e2=(1000,700,95,1800),ch=CHW,rv=('hall',80,4.8,26,5000,34))),
("Polar Pad",V(o1=('saw',50,0),o2=('saw','off',7,9),lv=(100,70,0),f=('lp24',3000,8,10,40),e1=(1100,1000,80,1000),e2=(1300,800,95,2400),ch=CHW,rv=('shim',88,7.5,30,7000,46,60,12))),
("VHS Chords",V(o1=('sqr',50,0),o2=('saw','off',0,9),lv=(90,90,0),f=('lp24',2600,8,25,45),e1=(15,600,40,350),e2=(18,700,75,500),ph=(0.22,60,900,45,4,40),ch=CHL,dl=dict(div='1/8D',fb=32,mix=20),rv=('hall',60,2.6,16,6000,22))),
("Synth Flute 85",V(o1=('tri',50,0),o2=('sin' if False else 'tri','off',12,0),lv=(100,25,3),f=('lp12',4200,6,10,60),e1=(30,300,60,200),e2=(50,300,90,260),l1=('tri',5.2,0),pt=(('wheel','pitch',9),),dl=dict(div='1/8D',fb=34,mix=20),rv=('plate',55,2.0,12,6500,22))),
("Rising Riser",V(o1=('noise',0,0),o2=('saw','off',0,0),lv=(70,40,40),f=('bp' if False else 'lp24',300,30,80,0),e1=(2800,2000,100,1200),e2=(2200,500,100,1400),dl=dict(div='1/4',fb=40,mix=24),rv=('hall',85,5.0,30,7000,34))),
("80s Marimba",V(o1=('ep',90,0),o2=('tri','off',12,0),lv=(100,30,0),f=('lp12',4200,4,20,60),e1=(1,320,0,200),e2=(1,520,0,260),dl=dict(div='1/8D',fb=30,mix=20),rv=('plate',50,1.8,10,6500,20))),
("Wide Wave Pad",V(o1=('saw',50,0),o2=('saw','off',0,12),lv=(100,100,0),f=('lp24',2200,10,20,40),e1=(1000,900,75,1000),e2=(1100,700,90,1800),l1=('tri',0.2,0),pt=(('lfo1','cut',18),),ch=CHW,rv=('hall',85,5.0,28,6500,34),dl=dict(div='1/4',fb=30,mix=16))),
("Final Credits",V(o1=('saw',60,0),o2=('tri','off',12,8),lv=(100,60,0),f=('lp24',3200,6,8,40),e1=(1400,1000,85,1200),e2=(1600,900,95,2800),ch=CHW,rv=('shim',90,8.0,30,7500,48,65,12),dl=dict(div='1/4',fb=30,mix=16))),
]
for _n,_d in LOFI: _fold(_d)
assert len(LOFI)==50,len(LOFI)
