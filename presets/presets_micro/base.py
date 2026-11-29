O1W={'saw':0,'sqr':1,'tri':2,'sin':3,'vox':4,'org':5,'ep':6,'bell':7,'dig':8,'noise':9}
O2W={'saw':0,'sqr':1,'tri':2}; O2M={'off':0,'ring':1,'sync':2,'rs':3}
FT={'lp24':0,'lp12':1,'bp':2,'hp':3}; LS1={'saw':0,'sqr':1,'tri':2,'sh':3}; LS2={'saw':0,'sqr':1,'sin':2,'sh':3}
SRC={'eg1':0,'eg2':1,'lfo1':2,'lfo2':3,'vel':4,'bend':5,'wheel':6,'key':7}
DST={'pitch':0,'pitch2':1,'ctrl':2,'noise':3,'cut':4,'amp':5,'pan':6,'lfo2':7}
DIV=['1/64','1/32T','1/32','1/16T','1/16','1/8T','1/16D','1/8','1/4T','1/8D','1/4','1/2T','1/4D','1/2','1/2D','1/1','2/1']
ARP={'up':0,'down':1,'alt1':2,'alt2':3,'rnd':4,'trig':5}; STG={2:0,4:1,6:2,8:3,12:4}
MODE={'poly':0,'mono':1,'uni':2}
def mk(mode='poly',glide=0,trig='multi',det=12,spr=50,bend=2,drift=30,
       o1=('saw',50,0),o2=('saw','off',0,0),lv=(100,0,0),
       f=('lp24',3000,20,30,50),dist=0,vel=40,
       e1=(5,400,30,300),e2=(3,300,80,250),
       l1=('tri',5,0),l1div=None,l2=('sin',3,0),wheel=40,pt=(),arp=None,
       eq=None,ph=None,ch=None,dl=None,vol=-6):
    assert glide<=4,glide
    assert mode!='mono' or True
    d={'kVolume':vol,'kMode':MODE[mode],'kGlide':glide,'kTrigger':1 if trig=='single' else 0,'kDetune':det,'kSpread':spr,'kBendRange':bend,'kDrift':drift,
       'kO1Wave':O1W[o1[0]],'kO1Ctrl':o1[1],'kO1Oct':o1[2],
       'kO2Wave':O2W[o2[0]],'kO2Mod':O2M[o2[1]],'kO2Semi':o2[2],'kO2Tune':o2[3],
       'kO1Level':lv[0],'kO2Level':lv[1],'kNoise':lv[2],
       'kFType':FT[f[0]],'kCutoff':f[1],'kReso':f[2],'kEg1Int':f[3],'kKeyTrack':f[4],'kDistortion':dist,'kVelSens':vel,
       'kL1Shape':LS1[l1[0]],'kL1Rate':l1[1],'kL1KeySync':l1[2],'kL2Shape':LS2[l2[0]],'kL2Rate':l2[1],'kL2KeySync':l2[2],'kWheelVib':wheel}
    if l1div: d['kL1TempoSync']=1; d['kL1Div']=DIV.index(l1div)
    for k,v in zip(('kE1A','kE1D','kE1S','kE1R'),e1): d[k]=v
    for k,v in zip(('kE2A','kE2D','kE2S','kE2R'),e2): d[k]=v
    for i,(s,t,a) in enumerate(pt[:4]): d[f'kP{i+1}Src']=SRC[s]; d[f'kP{i+1}Dest']=DST[t]; d[f'kP{i+1}Amt']=a
    if arp:
        d['kArpOn']=1; d['kArpType']=ARP[arp.get('type','up')]; d['kArpRange']=arp.get('range',1); d['kArpRes']=DIV.index(arp.get('res','1/16'))
        d['kArpGate']=arp.get('gate',70); d['kArpSwing']=arp.get('swing',0); d['kArpLatch']=1 if arp.get('latch') else 0
    if eq:
        d['kEqOn']=1
        lf=eq.get('lf',(200,0)); mf=eq.get('mf',(1000,1,0)); hf=eq.get('hf',(6000,0))
        d.update(kEqLowFreq=lf[0],kEqLowGain=lf[1],kEqMidFreq=mf[0],kEqMidQ=mf[1],kEqMidGain=mf[2],kEqHighFreq=hf[0],kEqHighGain=hf[1],kEqOutput=eq.get('out',0))
    if ph: d.update(kPhOn=1,kPhRate=ph[0],kPhDepth=ph[1],kPhCenter=ph[2],kPhFeedback=ph[3],kPhStages=STG[ph[4]],kPhMix=ph[5])
    if ch: d.update(kChOn=1,kChSpeed=ch[0],kChDepth=ch[1],kChSpread=ch[2],kChIntensity=ch[3],kChMix=ch[4])
    if dl:
        d['kDlOn']=1
        if 'div' in dl: d['kDlSync']=1; d['kDlDiv']=DIV.index(dl['div'])
        else: d['kDlTime']=dl.get('t',350)
        d.update(kDlFeedback=dl.get('fb',35),kDlMix=dl.get('mix',30),kDlHpf=dl.get('hpf',100),kDlWidth=dl.get('wid',50),
                 kDlDamp=dl.get('damp',8000),kDlReso=dl.get('reso',0),kDlResoFreq=dl.get('rf',1000),kDlRatio=dl.get('ratio',0))
    return d
CH=(0.4,45,70,35,45); CH2=(0.7,35,80,40,40)
