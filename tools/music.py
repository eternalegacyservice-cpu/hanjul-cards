import numpy as np, wave, sys
SR=44100
def note(f,dur,vel=0.5):
    t=np.arange(int(SR*dur))/SR
    # soft piano-like: a few harmonics with different decays
    s=(np.sin(2*np.pi*f*t)*np.exp(-t*2.2)+0.35*np.sin(2*np.pi*2*f*t)*np.exp(-t*3.5)+0.12*np.sin(2*np.pi*3*f*t)*np.exp(-t*5))
    a=np.minimum(1,t/0.008)
    return s*a*vel
def make(root=261.63, pattern=(0,2,4,7,4,2,7,4), total=10.0, bpm=84, seed=0):
    # pentatonic degrees in semitones: C D E G A
    sc=[0,2,4,7,9,12,14,16]
    out=np.zeros(int(SR*(total+3)))
    step=60.0/bpm/2
    n=int(total/step)
    rng=np.random.RandomState(seed)
    for i in range(n):
        d=sc[pattern[i%len(pattern)]%len(sc)]
        f=root*2**(d/12)
        nt=note(f,2.5,0.45+0.1*rng.rand())
        o=int(i*step*SR); out[o:o+len(nt)]+=nt
    # warm low pad: two long sustained notes
    for k,(d,start) in enumerate([(0,0.0),(7,total/2)]):
        f=root/2*2**(d/12); L=total/2+2
        t=np.arange(int(SR*L))/SR
        env=np.minimum(1,t/1.5)*np.exp(-np.maximum(0,t-(L-2))*1.2)
        pad=(np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*2*f*t))*env*0.12
        o=int(start*SR); out[o:o+len(pad)]+=pad[:len(out)-o]
    # simple reverb: sum of decaying echoes
    rv=np.zeros_like(out)
    for dly,g in [(0.09,0.35),(0.17,0.28),(0.29,0.2),(0.43,0.14),(0.61,0.09)]:
        o=int(dly*SR); rv[o:]+=out[:-o]*g
    out=out+rv*0.8
    out=out[:int(SR*total)]
    fade=int(SR*1.2)
    out[:fade]*=np.linspace(0,1,fade); out[-fade*2:]*=np.linspace(1,0,fade*2)
    out/=np.max(np.abs(out))*1.15
    return out
if __name__=="__main__":
    root=float(sys.argv[2]); seed=int(sys.argv[3])
    pats=[(0,2,4,3,4,2,3,1),(0,1,2,4,2,1,4,2),(4,3,2,0,2,3,4,5)]
    y=make(root=root,pattern=pats[seed%3],seed=seed)
    w=wave.open(sys.argv[1],'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((y*32767).astype(np.int16).tobytes()); w.close()
