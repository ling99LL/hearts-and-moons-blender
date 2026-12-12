"""Synthesize missing narration clips. The credential is never persisted."""
from pathlib import Path
import sys, os, json, time, base64, wave, io
import requests
ROOT=Path(__file__).resolve().parents[1]
def main():
    key=os.environ.get('MIMO_API_KEY','').strip()
    if not key: raise SystemExit('Set MIMO_API_KEY for synthesis. The included audio is ready to use offline.')
    clips=ROOT/'narration'
    chapters=json.loads((clips/'chapters.json').read_text(encoding='utf8'))
    for n,(title,start,end,line) in enumerate(chapters,1):
        path=clips/f'{n:02}.wav'
        if path.exists() or (len(sys.argv)>1 and str(n) not in sys.argv[1:]):continue
        body={'model':'mimo-v2.5-tts','messages':[
           {'role':'user','content':f'你是一位讲解三维动画的女老师。请用自然流畅、亲切明快的普通话讲解，咬字清楚，语调有起伏，重点数字和名词稍加重音。每秒约四个半汉字，句子之间有短暂停顿。总时长约{end-start-1}秒。只朗读原稿。'},
           {'role':'assistant','content':line.replace('|','').replace('布兰德','Blender')}],
            'audio':{'format':'wav','voice':'冰糖'},'stream':False}
        print(n,title,flush=True)
        for i in range(3):
            try:
                res=requests.post('https://api.xiaomimimo.com/v1/chat/completions',headers={'Authorization':'Bearer '+key},json=body,timeout=(12,120),allow_redirects=False)
            except requests.RequestException as e:
                print('network',type(e).__name__,flush=True);time.sleep(2**i);continue
            if res.status_code==200:break
            print('HTTP',res.status_code,flush=True)
            if res.status_code not in [429,500,502,503,504]:raise SystemExit('Check account, key and model availability')
            time.sleep(3*2**i)
        else:raise SystemExit('Try again later')
        data=base64.b64decode(res.json()['choices'][0]['message']['audio']['data'])
        with wave.open(io.BytesIO(data)) as w:
            nsec=w.getnframes()/w.getframerate()
            print('seconds',round(nsec,2),'target',end-start,'Hz',w.getframerate(),flush=True)
            if not 1<nsec<65:raise ValueError('Unexpected clip length')
        path.write_bytes(data)
if __name__=='__main__':main()
