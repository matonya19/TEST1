import subprocess,json,math,random,wave,struct
def sh(c):
    r=subprocess.run(c,shell=True,capture_output=True,text=True)
    if r.returncode: raise SystemExit(c[:300]+'\n'+r.stderr[-800:])
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
G="scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,eq=contrast=1.08:saturation=1.08,colorbalance=rs=-0.04:bs=0.05:rm=-0.06:bm=0.05:rh=-0.05:bh=0.04,unsharp=5:5:0.9:5:5:0.0,fps=30,format=yuv420p"
V={k:dur(f'{k}.mp3') for k in ['v1','v2','v3','v4','v5','v6','v7']}
HEAD=0.4;TAIL=0.4;XF=0.25
# scene: (name, src, voice, extra vf)
sc=[('s1','k1b.mp4','v1',None),('s2','kc2.mp4','v2',None),('s3','kc3.mp4','v3',None),('s4','kn4.mp4','v4',None),('s5','kc5.mp4','v5','fix5'),('s6','kn6_logo.mp4','v6','two'),('s7',None,'v7',None)]
starts=[];t=0;lens=[]
for i,(n,src,v,x) in enumerate(sc):
    L=V[v]+HEAD+TAIL
    lens.append(L);starts.append(t);t+=L-(XF if i<len(sc)-1 else 0)
total=t
files=[]
for i,(n,src,v,x) in enumerate(sc):
    L=lens[i]+(XF if i<len(sc)-1 else 0)
    out=f'sc_{n}.mp4'
    if n=='s7':
        sh(f'ffmpeg -nostdin -v error -y -framerate 30 -i ../dec/r/frE/f%05d.jpg -t {L:.3f} -vf format=yuv420p -c:v libx264 -preset veryfast -crf 16 {out}')
    else:
        src_d=5.0
        if x=='zoom':
            base=f'setpts=1.1*PTS,tpad=stop_mode=clone:stop_duration=8,{G.split(",fps")[0]},fps=30,'
            Z=f"scale=w='1080*(1+0.05*t/{L:.2f})':h=-2:eval=frame,crop=1080:1920:'(iw-1080)/2':'(ih-1920)/2',format=yuv420p"
            vf=f'setpts=1.1*PTS,tpad=stop_mode=clone:stop_duration=8,'+G+','+Z
        elif x=='two':
            for nm,sr_ in (('a6a','kn6_logo.mp4'),('a6b','kn7.mp4')):
                sh(f'ffmpeg -nostdin -v error -y -i {sr_} -an -vf "setpts=1.1*PTS,{G}" -t 5.5 -c:v libx264 -preset veryfast -crf 16 {nm}.mp4')
            Z6=f"scale=w='1080*(1+0.04*t/{L:.2f})':h=-2:eval=frame,crop=1080:1920:'(iw-1080)/2':'(ih-1920)/2',format=yuv420p"
            sh(f'ffmpeg -nostdin -v error -y -i a6a.mp4 -i a6b.mp4 -filter_complex "[0][1]xfade=transition=fade:duration=0.4:offset=5.1,tpad=stop_mode=clone:stop_duration=3,{Z6}" -t {L:.3f} -c:v libx264 -preset veryfast -crf 16 {out}')
            files.append(out);continue
        elif x=='fix5':
            Z5=f"scale=w='1080*(1+0.05*t/{L:.2f})':h=-2:eval=frame,crop=1080:1920:'(iw-1080)/2':'(ih-1920)/2',format=yuv420p"
            vf='trim=0:2.0,setpts=1.6*(PTS-STARTPTS),minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc,tpad=stop_mode=clone:stop_duration=4,'+G+','+Z5
        else:
            f=max(1.0,L/src_d) if L>src_d else 1.0
            vf=(f'setpts={f:.3f}*PTS,' if f>1 else '')+G
        sh(f'ffmpeg -nostdin -v error -y -i {src} -an -vf "{vf}" -t {L:.3f} -c:v libx264 -preset veryfast -crf 16 {out}')
    files.append(out)
# xfade chain
inp=' '.join(f'-i {f}' for f in files)
fc='';prev='[0]';cum=lens[0]-XF+XF
off=0
for i in range(1,len(files)):
    off=sum(lens[:i])-XF*i+XF*(i-1)*0  # placeholder
fc=''
offs=[];acc=0
for i in range(1,len(files)):
    acc+=lens[i-1]-XF if i>1 else lens[0]-XF
    offs.append(acc)
# recompute properly: offset_i = starts[i]
offs=[starts[i] for i in range(1,len(files))]
for i in range(1,len(files)):
    fc+=f"{prev}[{i}]xfade=transition=fade:duration={XF}:offset={offs[i-1]:.3f}[x{i}];"
    prev=f'[x{i}]'
fc=fc.rstrip(';').rsplit('[x',1)[0]+'[v]'
sh(f'ffmpeg -nostdin -v error -y {inp} -filter_complex "{fc}" -map "[v]" -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p video.mp4')
tl={'starts':starts,'lens':lens,'total':total,'voice_t':[starts[i]+HEAD for i in range(len(sc))]}
json.dump(tl,open('tl_chem.json','w'));print(json.dumps(tl))
