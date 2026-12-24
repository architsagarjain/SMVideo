# "Auld Lang Syne" (public domain melody) - original orchestral-pop arrangement, 96 bpm, F major
import mido, subprocess, numpy as np
from mido import Message as M, MidiFile, MidiTrack, MetaMessage
B=.625; TPB=480; S=lambda b:int(round(b*TPB))
ev={}   # stem -> list (beat,on/off msg)
def note(st,ch,b,d,n,v):
    ev.setdefault(st,[]).append((b,M('note_on',channel=ch,note=int(n),velocity=int(min(127,v))))); ev[st].append((b+d,M('note_off',channel=ch,note=int(n))))
def prog(st,ch,p,vol=100,pan=64): ev.setdefault(st,[]).append((0,M('program_change',channel=ch,program=p))); ev[st]+= [(0,M('control_change',channel=ch,control=7,value=vol)),(0,M('control_change',channel=ch,control=10,value=pan))]
# downbeat of the tune at beat 5 (3.125 s)
prog('mel',0,60,110,50); prog('mel',1,56,92,76); prog('mel',2,48,115,64); prog('bell',0,9,105,80); prog('bell',1,14,100,50); prog('bell',2,8,90,40)
prog('str',0,48,105,45); prog('str',1,44,95,70); prog('str',2,52,95,64); prog('low',0,43,110,72); prog('low',1,58,85,60); prog('low',2,38,90,64); prog('perc',0,47,120,60); prog('pno',0,0,100,64)
C5=72;F=77;G=79;A=81;C6=84;D6=86
mel=[(4,1,C5),(5,1.5,F),(6.5,.5,F),(7,1,F),(8,1,A),(9,1.5,G),(10.5,.5,F),(11,1,G),(12,1,A),(13,1.5,F),(14.5,.5,F),(15,1,A),(16,1,C6),(17,2,D6),(19,1,C6),(20,.5,A),(20.5,.5,G),(21,3,F)]
for b,d,n in mel:
    note('mel',0,b,d*.96,n-12,112); note('mel',2,b,d*.98,n,104)
    if b>=13: note('mel',1,b,d*.92,n-0,96)
    note('bell',0,b,d,n+12,92 if b<5 else 84); 
    if b>=5: note('bell',1,b,d,n,70)
    note('pno',0,b,d,n,78)
ch={5:(53,[65,69,72]),9:(48,[64,67,70,72]),13:(53,[65,69,72]),15:(51,[63,69,72]),17:(46,[62,65,70]),19:(48,[64,67,70]),21:(41,[60,65,69,72])}
ks=sorted(ch); 
for i,b in enumerate(ks):
    e=ks[i+1] if i+1<len(ks) else 23.6; bs,c=ch[b]
    for n in c: note('str',0,b,e-b,n,96); note('str',2,b,e-b,n,84)
    for q in np.arange(b,min(e,21),.5):
        k=int((q-b)*2); note('bell',2,q,.45,c[k%len(c)]+12+(12 if k%4>=2 else 0),62); note('pno',0,q,.45,c[(k*2)%len(c)]-0,58)
        note('low',2,q,.4,bs-12 if bs>45 else bs,96 if k%2==0 else 78)
    note('low',0,b,e-b,bs-0,108); note('low',0,b,e-b,bs-12 if bs>47 else bs,100); note('low',1,b,e-b,bs-0,92)
# intro: held C pedal, tremolo strings swelling, clock ticks, rising harp
for n in (48,60,67): note('str',1,0,5,n,70)
note('low',0,0,5,36,80)
for i,n in enumerate([60,64,67,70,72,76,79,82,84,88,91,94]): note('bell',2,3+i/6,.4,n,50+i*4)
for i in range(16): note('perc',0,3+i/8,.12,41 if i%2 else 41,40+i*5)      # timpani roll
for b in (5,9,13,17,21): note('perc',0,b,1,41 if b!=17 else 46,122)
for i in range(8): note('perc',0,16+i/8,.12,41,60+i*7)
for i in range(8): note('perc',0,20+i/8,.12,36+0,60+i*7)
# kit (ch 9)
def dr(b,n,v): note('drum',9,b,.1,n,v)
for b in range(5): dr(b,76,64); dr(b+.5,77,40)
for i in range(16): dr(3+i/8,38,18+i*6)
for b in (5,13,17,21): dr(b,49,118); dr(b,57,96)
dr(9,55,85)
for b in np.arange(5,21,1): dr(b,36,120); dr(b+.5,46,58); dr(b+.25,42,46); dr(b+.75,42,50)
for b in np.arange(6,21,2): dr(b,39,104); dr(b,38,92)
for b in (12,16,20):
    for i in range(4): dr(b+i/4,(50,48,45,41)[i],100+i*6)
dr(21,36,125); dr(21,41,120)
for s_ in ('4.0','16.0','20.0'): pass
for st,l in ev.items():
    m=MidiFile(ticks_per_beat=TPB); t=MidiTrack(); m.tracks.append(t); t.append(MetaMessage('set_tempo',tempo=int(B*1e6))); last=0
    if st!='drum': 
        for c in range(4): t.append(M('control_change',channel=c,control=91,value=70))
    for b,x in sorted(l,key=lambda q:(S(q[0]),q[1].type!='note_off')): t.append(x.copy(time=S(b)-last)); last=S(b)
    m.save(f'm_{st}.mid')
ps=[(st,subprocess.Popen(['fluidsynth','-ni','-g','0.6','-r','48000','-o','synth.reverb.room-size=0.7','-o','synth.reverb.level=0.6','-F',f'm_{st}.wav','/usr/share/sounds/sf3/MuseScore_General_Full.sf3' if __import__('os').path.exists('/usr/share/sounds/sf3/MuseScore_General_Full.sf3') else '/usr/share/sounds/sf2/FluidR3_GM.sf2',f'm_{st}.mid'],stdout=-3,stderr=-3)) for st in ev]
for st,p in ps: p.wait()
import wave
for st in ev:
    w=wave.open(f'm_{st}.wav'); x=np.frombuffer(w.readframes(-1),np.int16)/32768.; e=[np.sqrt((x[int(k*96000*1.25):int((k+1)*96000*1.25)]**2).mean()) for k in range(12)]; print(st,len(x)/96000,np.abs(x).max().round(2),np.round(e,3))
