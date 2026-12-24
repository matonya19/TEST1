import wave,struct,math,random,json,subprocess
random.seed(3)
tl=json.load(open('tl_chem.json'));S=tl['starts'];sr=48000;total=tl['total']+0.5;N=int(sr*total)
b=[0.0]*N
def add(t,sig):
    i0=int(t*sr)
    for i,x in enumerate(sig):
        j=i0+i
        if 0<=j<N:b[j]+=x
def env(n,a=0.005,d=8): return [min(1,i/(a*sr))*math.exp(-i/sr*d) for i in range(n)]
def tone(f,dur,amp,d=6,harm=(1,)):
    n=int(dur*sr);e=env(n,0.004,d);return [amp*e[i]*sum(math.sin(2*math.pi*f*h*i/sr)/h for h in harm) for i in range(n)]
def noise(dur,amp,lp=0.2,d=10,a=0.01):
    n=int(dur*sr);e=env(n,a,d);y=0;o=[]
    for i in range(n):
        y+=lp*(random.uniform(-1,1)-y);o.append(amp*e[i]*y)
    return o
def swell(f,dur,amp):
    n=int(dur*sr);return [amp*math.sin(math.pi*i/n)**2*math.sin(2*math.pi*(f+10*i/n)*i/sr) for i in range(n)]
# s1
add(S[0]+0.15,tone(880,0.8,0.18,5,(1,2)));add(S[0]+0.15,tone(1318,0.8,0.1,5))
# s2 paper rustle
for t in (1.0,1.5,2.4): add(S[1]+t,noise(0.35,0.6,0.5,9))
# s3
add(S[2]+0.8,swell(90,2.2,0.35));add(S[2]+3.4,noise(0.25,0.4,0.6,12))
# s4 thumps
for t in (0.9,1.9): add(S[3]+t,tone(70,0.4,0.7,10)); add(S[3]+t,noise(0.2,0.3,0.15,18))
add(S[3]+3.4,tone(50,0.8,0.9,5));add(S[3]+3.4,noise(0.4,0.5,0.1,10))
# s5
add(S[4]+0.5,tone(660,0.9,0.15,4,(1,2)));add(S[4]+0.5,tone(990,0.9,0.1,4));add(S[4]+2.0,noise(0.35,0.5,0.5,9))
# s6 call ping + typing
add(S[5]+0.3,tone(784,0.35,0.2,9));add(S[5]+0.55,tone(1047,0.5,0.2,7))
for t in (4.8,5.0,5.15,5.4,5.55,5.7): add(S[5]+t,noise(0.04,0.8,0.7,60,0.001))
# s7
add(S[6]+1.1,tone(523,1.0,0.2,4,(1,2,3)));add(S[6]+1.1,tone(784,1.0,0.12,4));add(S[6]+3.1,tone(1047,0.8,0.18,6,(1,2)))
# pad: warm chords
ch=[(220,261.6,329.6),(174.6,220,261.6),(261.6,329.6,392),(196,246.9,293.7)]
n8=int(4*sr)
for k in range(int(total//4)+1):
    f=ch[k%4];t0=k*4
    for fr in f:
        n=n8+int(0.5*sr)
        add(t0,[0.035*math.sin(math.pi*min(i,n-i)/(0.6*sr) if min(i,n-i)<0.6*sr else math.pi/2)*math.sin(2*math.pi*fr*i/sr) for i in range(n)])
pk=max(abs(x) for x in b);b=[x/pk*0.9 for x in b]
w=wave.open('sfx_chem.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr)
w.writeframes(b''.join(struct.pack('<h',int(x*32767)) for x in b));w.close()
# voice mix
cmd=['ffmpeg','-nostdin','-v','error','-y']
for k in range(1,8): cmd+=['-i',f'v{k}.mp3']
fc=''.join(f"[{i}:a]loudnorm=I=-17:TP=-1.5,aresample=48000,adelay={int(tl['voice_t'][i]*1000)}|{int(tl['voice_t'][i]*1000)},apad[x{i}];" for i in range(7))
fc+=''.join(f'[x{i}]' for i in range(7))+f"amix=inputs=7:normalize=0:duration=longest,atrim=0:{total},loudnorm=I=-15:TP=-1.5,aresample=48000[a]"
subprocess.run(cmd+['-filter_complex',fc,'-map','[a]','-ar','48000','voice_chem.wav'],check=True)
