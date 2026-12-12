"""Conform the included voice takes, measure pauses, master speech and make subtitle cues."""
import os,re,json,subprocess,wave
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
ff=os.environ.get('FFMPEG_BINARY','ffmpeg')
src=ROOT/'narration'; sub=ROOT/'subtitles'; edit=ROOT/'editing'
def proc(cmd,data=None):
    return subprocess.run([ff,'-loglevel','error','-y',*cmd],input=data,stdout=subprocess.PIPE,check=True).stdout
def stamp(ts,ass=False):
    c=100 if ass else 1000
    s=round(ts*c)
    return f"{s//(3600*c):02}:{s//(60*c)%60:02}:{s//c%60:02}"+(("."+f"{s%c:02}") if ass else (","+f"{s%c:03}"))
def main():
    script=json.loads((src/'chapters.json').read_text(encoding='utf8'))
    marks=json.loads((src/'starts.json').read_text(encoding='utf8')) if (src/'starts.json').exists() else {}
    segments=[];tokens=[];sr=48000
    for i,(title,l,r,s) in enumerate(script,1):
        wav=src/f'{i:02}.wav'
        with wave.open(str(wav)) as w:length=w.getnframes()/w.getframerate()
        tempo=length/(r-l-.15)
        bs=proc(['-i',str(wav),'-ar',str(sr),'-ac','1','-af',f'highpass=f=68,atempo={tempo:.8f},loudnorm=I=-16.2:LRA=7:TP=-2.0','-f','s16le','-'])
        data=np.frombuffer(bs,'<i2').copy();gap=(r-l)*sr-len(data)
        assert gap>=0
        lead=min(gap//2,int(sr*.11))
        segments.append(np.pad(data,(lead,gap-lead)))
        chunks=s.split('|')
        chars=lambda s:len(re.sub(r'[^\w]','',s))
        starts=marks.get(str(i)) or [length*chars(''.join(chunks[:k]))/chars(s) for k in range(len(chunks))]
        assert len(chunks)==len(starts)
        times=[l+max(0.,t/tempo+lead/sr-.081) for t in starts]+[r-.06]
        for k,line in enumerate(chunks):
            tokens.append([round(times[k],3),round(times[k+1]-.027,3),line.rstrip('，。')])
        print(i,round(tempo,2),[round(t-l,1) for t in times])
    audio=np.concatenate(segments)
    assert len(audio)==180*sr
    with wave.open(str(edit/'voice-48k.wav'),'wb') as w:
        w.setnchannels(1);w.setframerate(sr);w.setsampwidth(2);w.writeframes(audio.tobytes())
    (sub/'zh-CN.srt').write_text(''.join(f'{k}\n{stamp(a)} --> {stamp(b)}\n{t}\n\n' for k,(a,b,t) in enumerate(tokens,1)),encoding='utf8')
    (sub/'zh-CN.vtt').write_text('WEBVTT\n\n'+''.join(f'{stamp(a).replace(",",".")} --> {stamp(b).replace(",",".")}\n{t}\n\n' for a,b,t in tokens),encoding='utf8')
    (sub/'cues.json').write_text(json.dumps(tokens,ensure_ascii=False,indent=2),encoding='utf8')
    ass="""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Voice,Moon Text,56,&H00F1F7FF,&H0099C3FF,&H001D1324,&H40170915,0,0,0,0,100,100,1,0,1,1,0,2,40,40,44,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    ass+=''.join(f'Dialogue: 0,{stamp(a,True)},{stamp(b,True)},Voice,,0,0,0,,{{\\fad(75,52)\\move(960,1045,960,1037,0,130)}}{line}\n' for a,b,line in tokens)
    (sub/'zh-CN.ass').write_text(ass,encoding='utf8')
if __name__=='__main__':main()
