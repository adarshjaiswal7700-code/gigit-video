# Builds the final audio mix: VO segments + music (ducked under VO) + timed SFX
import subprocess
VO = [("s1",0.6),("s2",8.35),("s3",17.6),("s4",31.5),("s5",42.3),("s6",53.1),("s7",62.9)]
v3=17.6
SFX = [("bassdrop",0.0,1.0),("shutter",0.25,0.8),("shutter",0.85,0.8),("shutter",1.45,0.8),
  ("whoosh",8.15,0.6)] + [("pop",8.4+i*0.45,0.25) for i in range(6)] + [
  ("trash",12.3,0.6),("swell",16.4,0.55),("lock",17.55,0.9)] + [("pop",v3+c,0.35) for c in (6.7,7.2,7.8,8.3,9.0)] + [
  ("chime",31.45,0.7),("pop",34.6,0.7),("pop",37.0,0.45),("pop",38.5,0.45),("pop",40.7,0.45),
  ("whoosh",42.05,0.5),("pop",43.9,0.5),("ding",47.05,0.7),("beep",47.6,0.6),("pop",50.6,0.5),
  ("whoosh",52.85,0.5),("tick",59.4,0.35),("whoosh",62.45,0.5),("logo",70.6,0.8)]
args=["ffmpeg","-y","-loglevel","error","-i","audio/music.mp3"]
for n,_ in VO: args+=["-i",f"audio/{n}.trim.wav"]
for n,_,_ in SFX: args+=["-i",f"audio/sfx/{n}.mp3"]
f=[]
for i,(n,t) in enumerate(VO,1):
    f.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(t*1000)}:all=1[vo{i}]")
f.append("".join(f"[vo{i}]" for i in range(1,len(VO)+1))+f"amix=inputs={len(VO)}:normalize=0,apad=whole_dur=73.2,highpass=f=70,acompressor=threshold=-18dB:ratio=3:attack=5:release=120,volume=1.6[vo]")
f.append("[vo]asplit=2[vomix][vokey]")
f.append("[0:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.55,afade=t=out:st=72.0:d=1.1[mus]")
f.append("[mus][vokey]sidechaincompress=threshold=0.04:ratio=6:attack=40:release=450:makeup=1[musd]")
base=1+len(VO)
for j,(n,t,v) in enumerate(SFX):
    f.append(f"[{base+j}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={int(t*1000)}:all=1[x{j}]")
f.append("".join(f"[x{j}]" for j in range(len(SFX)))+f"amix=inputs={len(SFX)}:normalize=0,volume=0.8[sfx]")
f.append("[vomix][musd][sfx]amix=inputs=3:normalize=0,atrim=0:73,alimiter=limit=0.89,loudnorm=I=-14:TP=-1.5:LRA=11[out]")
args+=["-filter_complex",";".join(f),"-map","[out]","-ar","48000","-c:a","pcm_s16le","audio/mix.wav"]
subprocess.run(args,check=True); print("mixed")
