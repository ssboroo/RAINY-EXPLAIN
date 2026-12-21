"""Rate and silence checks on PCM audio without extra runtime dependencies."""
from array import array
from dataclasses import dataclass
import math, re, sys, wave

@dataclass(frozen=True)
class Reading:
    source: object
    start: float
    end: float
    rate: float
    longest_gap: float
    penalty: float

def inspect_take(source, text, target=11.5):
    with wave.open(str(source),'rb') as f:
        sr=f.getframerate()
        if f.getnchannels()!=1 or f.getsampwidth()!=2 or not 8000<=sr<=96000 or f.getnframes()>sr*90:
            raise ValueError('Expected a short mono 16-bit voice take')
        samples=array('h',f.readframes(f.getnframes()))
    if sys.byteorder=='big':samples.byteswap()
    stride=round(sr*.02)
    peaks=[max(map(abs,samples[i:i+stride])) for i in range(0,len(samples),stride)]
    threshold=max(70,max(peaks,default=0)*.012)
    voiced=[i for i,v in enumerate(peaks) if v>threshold]
    if len(voiced)<4:raise ValueError('Empty voice take')
    start=max(0,voiced[0]*stride/sr-.085)
    end=min(len(samples)/sr,(voiced[-1]+1)*stride/sr+.145)
    rate=len(re.findall(r'\w',text))/(end-start)
    gap=max((y-x-1 for x,y in zip(voiced,voiced[1:])),default=0)*stride/sr
    clip=sum(p>=32760 for p in peaks)/len(voiced)
    penalty=abs(math.log(max(rate,0.01)/target))+max(0,gap-.50)*1.5+clip*2
    return Reading(source,start,end,rate,gap,penalty)

def choose(takes,text,target):
    readings=[]
    for path in takes:
        try:readings.append(inspect_take(path,text,target))
        except (ValueError,wave.Error,EOFError,FileNotFoundError):continue
    if not readings:raise ValueError('No audible synthesis')
    return min(readings,key=lambda r:r.penalty)

def filters(take):
    return (f'atrim=start={take.start:.4f}:end={take.end:.4f},asetpts=PTS-STARTPTS,'
            'highpass=f=65,lowpass=f=10000,'
            'acompressor=threshold=0.16:ratio=1.7:attack=18:release=150,'
            'loudnorm=I=-17:TP=-2:LRA=9,aresample=48000,'
            'afade=t=in:d=0.015,areverse,afade=t=in:d=0.025,areverse,adelay=140:all=1')
