# Records job.json with ElevenLabs. The key comes from the repository's secret and is never printed or saved.
import json,os,time,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor
K=os.environ.get("ELEVENLABS_API_KEY","").strip();J=json.load(open("job.json"));os.makedirs("out",exist_ok=True);stop=[]
def one(x):
    n,l=x;res="not tried"
    if not K:return n,"the secret ELEVENLABS_API_KEY is missing"
    for k in range(4):
        if stop:return n,stop[0]
        r=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{l['voice']}?output_format=mp3_44100_128",json.dumps({"text":l["text"],"model_id":"eleven_v4_turbo",**({"voice_settings":l["settings"]} if l.get("settings") else {})}).encode(),{"xi-api-key":K,"Content-Type":"application/json"})
        try:
            a=urllib.request.urlopen(r,timeout=90).read()
            if len(a)<3000:res="empty recording";continue
            open(f"out/{n}.mp3","wb").write(a);return n,"ok"
        except urllib.error.HTTPError as e:
            try:d=json.loads(e.read())["detail"]
            except Exception:d={}
            d=d if isinstance(d,dict) else {"message":str(d)}
            res=f"HTTP {e.code} {d.get('status') or d.get('code') or ''}: {str(d.get('message',''))[:160]}".replace(K,"***")
            if e.code in(400,401,402,403,404,422):stop.append(res);break
        except Exception as e:res=type(e).__name__
        time.sleep(3*(k+1))
    return n,res
with ThreadPoolExecutor(3) as p:R=dict(p.map(one,J["lines"].items()))
json.dump({"job":J["job"],"lines":R},open("out/result.json","w"),indent=1)
print(sum(v=="ok" for v in R.values()),"of",len(R),"recorded");[print(k,v) for k,v in R.items() if v!="ok"]
