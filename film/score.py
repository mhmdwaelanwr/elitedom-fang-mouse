"""22 second original electronic cue. All notes and Foley are synthesized at 48 kHz."""
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile

rate=48000
rng=np.random.default_rng(1701)
tau=np.pi*2
mix=np.zeros((22*rate,2))
send=np.zeros_like(mix)

def time(duration):
    return np.arange(round(duration*rate))/rate

def noise(t,lo,hi):
    s=signal.butter(2,[lo,hi],btype='bandpass',fs=rate,output='sos')
    n=signal.sosfilt(s,rng.normal(size=len(t)))
    return n/max(.001,n.std())

def env(t,attack=.005,release=.03):
    return np.minimum(1,t/attack)*np.minimum(1,(t[-1]-t)/release)

def put(at,x,pan=0,room=.1):
    i=round(rate*at)
    n=min(len(x),len(mix)-i)
    if n<=0:return
    a=x[:n,None]*np.sqrt([1-pan,1+pan])
    mix[i:i+n]+=a
    send[i:i+n]+=room*a

def pitch(n):
    return 440*2**((n-69)/12)

def hit(at,vol=1):
    t=time(.57)
    th=tau*(48*t+3.3*(1-np.exp(-t*48))+1.8*(1-np.exp(-t*125)))
    body=np.tanh(1.55*np.sin(th))*np.exp(-7.2*t)
    snap=noise(t,800,5000)*np.exp(-t*220)
    put(at,vol*(.53*body+.12*snap)*env(t,.0009,.05),0,.07)

def clack(at,vol=.2,pan=0,tune=1):
    t=time(.128)
    metal=sum(np.sin(tau*t*tune*f)*np.exp(-decay*t) for f,decay in [(936,107),(1734,162),(5710,220),(3160,162)])
    sound=.65*noise(t,1300,11400)*np.exp(-t*204)+.45*metal
    put(at,vol*sound*env(t,.00045,.025),pan,.36)

def air(at,duration,vol,pan,reverse=False):
    t=time(duration)
    pct=t/duration
    bright=noise(t,3600,13400)
    low=noise(t,100,1040)
    mid=noise(t,600,4600)
    wave=np.sin(tau*(39*t+41*t*t/duration))
    sound=vol*env(t,.06,.018)*pct**2.2*(.51*mid+.23*low+.28*bright*pct+.6*wave)
    if reverse:sound=sound[::-1]
    put(at,sound,pan,.29)

def bass(at,n,span=.4,v=1):
    t=time(span)
    th=tau*t*pitch(n)
    note=np.tanh(1.36*np.sin(th+.38*np.sin(2*th)*np.exp(-15*t))+.44*np.sin(th*2)+.17*np.sin(th*3))
    put(at,v*note*env(t,.015,.053)*np.exp(-t*2.65)*.33,0,.02)

def note(at,n,vol=.1,pan=0,span=1):
    t=time(span)
    phase=tau*pitch(n)*t
    s=np.sin(phase+.92*np.sin(2.001*phase)*np.exp(-18*t))+.18*np.sin(phase*3.004)
    put(at,s*vol*np.exp(-5.2*t)*env(t,.0025,.13),pan,.56)

def chord(at,notes,length):
    t=time(length)
    for i,n in enumerate(notes):
        phase=tau*pitch(n)*t
        tone=np.sin(phase+.7*np.sin(2*t))+.5*np.sin(phase*1.004)+.22*np.sin(phase*2.006)
        put(at,tone*env(t,.26,.65)*.042,(i-1.5)*.45,.35)

def clap(at,vol):
    t=time(.29)
    p=noise(t,920,7100)*np.exp(-t*19.6)+.48*np.sin(tau*(178*t+.7*(1-np.exp(-75*t))))*np.exp(-26*t)
    put(at,vol*p*env(t,.002,.042),-.1,.42)
    clack(at+.012,.095,.22,.7)

for at,notes,length in [(0,[38,50,57,65],2.9),(2.5,[34,53,60,65],2.8),(5,[36,55,62,64],2.3),
                      (6.5,[38,53,57,64],2.65),(8.5,[34,53,57,62],2.7),(10.5,[29,53,60,64],2.5),
                      (12.5,[36,55,60,62],2.54),(14.5,[33,52,57,64],1.52),(15.5,[34,53,57,62],2.39),
                      (17.5,[36,55,60,64],1.77),(19,[38,50,57,65],3)]:
    chord(at,notes,length)

hit(0,.96)
clack(.012,.28,-.4)
clack(.097,.16,.38,.76)
air(.03,.62,.141,-.32,True)
note(.35,81,.112,.34)
for at in [.5,1.25,2,2.5,3.5,4.5,5,5.75,6.5,7.25,7.5,8.5,9.25,9.5,10.5,11.25,11.5,12.5,13.25,13.5,14.5,15.5,16.25,16.5,17.5,18,19]:
    hit(at,.54 if at in [2.5,3.5,4.5] else 1.06 if at in [6.5,10.5,15.5,19] else .8)
for at,n in [(.6,26),(1.42,26),(2.56,34),(3.57,34),(4.66,36),(5.08,24),(5.88,24),(6.6,26),
             (7.61,26),(8.62,22),(9.62,22),(10.61,29),(11.61,29),(12.61,24),(13.61,24),
             (14.58,33),(15.61,22),(16.61,22),(17.63,24),(18.08,24),(19.09,26),(20,38)]:
    bass(at,n,.98 if at>=19 else .49)
    if 6<at<18:bass(at+.55,n+12,.204,.53)
for i,root in enumerate([74,69,65,76,74,69,65,62,69,74,77,81,79,76,72,67]):
    at=2.5+i*.25
    note(at,root,.079*(1.16 if i%4==0 else .68),np.sin(i*1.23)*.64,.83)
    clack(at,.062,np.cos(i*.95)*.6,1.4)
for j in range(16):
    at=6.5+j*.5
    if j%4 in (2,):clap(at,.105)
    clack(at+.25,.065,(-1)**j*.5,2.1)
    if j%4 in (0,3):clack(at+.375,.048,.1,1.64)
    if j%2==1:
        note(at+.125,[74,81,77,72,69,65,67,69][j//2],.086,(-1)**(j//2)*.35)
for at,span,vol,side in [(2.5,.46,.144,.32),(5,.63,.117,-.5),(6.5,.83,.187,.4),(7.64,.8,.133,-.3),
                         (10.5,.74,.17,.41),(12.5,.39,.15,-.4),(14.5,.4,.145,.24),(15.5,.67,.176,-.37),
                         (17.4,1.34,.107,-.31),(18.02,.55,.132,.33),(19,.67,.187,.05)]:
    air(at-span,span,vol,side)
    air(at,.8*span,.85*vol,-side,True)
for i,at in enumerate([6.93,7.1,7.31,7.48,7.61,7.81,8,8.24,8.38,8.5,16.12,16.57,16.77,16.97,17.15,17.33,17.5,17.68,17.78,17.94,18.03,18.16]):
    clack(at,.185+.071*(i%3==0),(-1)**i*.55,1.32-i%4*.19)
for j in range(27):
    # Match the rate of the wheel tread passing the encoder.
    seconds=2*(1-np.sqrt(1-j/28))
    clack(10.5+seconds,.117,.24*np.cos(seconds*4),.73)
for j in range(12):
    note(15.5+j*.25,[62,65,69,74,77,81][j%6],.078,.45*np.sin(j))
for at,n in [(14.5,93),(14.625,81),(18,81),(19,62),(19.18,69),(19.37,77),(20.01,81)]:
    note(at,n,.127,-.34 if n%2 else .34,1.8)
clack(18.18,.31,-.15,.68)
clack(18.225,.14,.18,.99)
clack(19,.23,0,.56)
# Damped stereo room and short early reflections
for ch in [0,1]:
    t=time(1.7)
    ir=noise(t,170,5750)*np.exp(-t*4.8)*env(t,.044,.12)
    ir*=.73/np.sqrt((ir**2).sum())
    for delay,strength in [(.109,.31),(.252,.24),(.376,.13)]:ir[round((delay+.011*ch)*rate)]+=strength
    mix[:,ch]+=signal.fftconvolve(send[:,1-ch],ir)[:len(mix)]
mix=signal.sosfilt(signal.butter(2,29,btype='highpass',fs=rate,output='sos'),mix,axis=0)
mix=.77*np.tanh(mix*1.65)*env(time(22),.003,.53)[:,None]
wavfile.write(str(Path(__file__).parent.parent/'build'/'score.wav'),rate,np.int16(mix*32767))
