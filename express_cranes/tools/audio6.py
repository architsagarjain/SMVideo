"""Sound of the re-timed cut: the delivered soundtrack up to beat 43, then the new closing section, joined on the beat and level-matched. audio6.py OLD.wav NEW.wav OUT.wav"""
import sys,wave,numpy as np
rd=lambda p:(lambda w:np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).astype(np.float64)/32768)(wave.open(p)); o,n=rd(sys.argv[1]),rd(sys.argv[2]); SR=48000; B=1247/69/30
j=int(43*B*SR)-int(.012*SR); a=int(39*B*SR); db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9); g=10**((db(o[a:j])-db(n[a:j]))/20); n=n*g; k=int(.010*SR)
c=np.corrcoef(o[j-SR:j].mean(1),n[j-SR:j].mean(1))[0,1]; r=np.linspace(0,1,k)[:,None]; out=n.copy(); out[:j]=o[:j]; out[j-k:j]=o[j-k:j]*(1-r)+n[j-k:j]*r
pk=np.abs(out).max(1); h=int(.004*SR); from_=np.lib.stride_tricks.sliding_window_view(np.pad(pk,(h,h)),2*h+1).max(1); q=np.minimum(1,.86/np.maximum(from_,1e-6)); w=np.hanning(2*h+1); q=np.convolve(np.pad(q,(h,h),'edge'),w/w.sum(),'valid'); q[:j]=np.maximum(q[:j],1) ; out*=q[:,None]
wv=wave.open(sys.argv[3],'wb'); wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((np.clip(out,-.98,.98)*32767).astype('<i2').tobytes()); wv.close()
print('gain %.2f dB, match before the join %.3f, limiter max %.1f dB'%(20*np.log10(g),c,20*np.log10(q.min())),'| level per beat',' '.join('%.0f'%db(out[int(i*B*SR):int((i+1)*B*SR)]) for i in range(34,77)))
