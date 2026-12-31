"""Мультфильмнің дауысы, дыбысы және уақыт кестесі. python3 Мәтін/multfilm/dauys.py Мәтін/multfilm/bolim1.json"""
import json, os, sys, wave, subprocess
import numpy as np
sys.path.insert(0, ".claude/skills/matin-video/scripts")
import matin as T
SR, FPS = 48000, 30
plan = json.load(open(sys.argv[1])); wd = ".matin/" + plan["name"]; os.makedirs(wd, exist_ok=True)
rng = np.random.default_rng(4)
def load(p, af="anull", cut=None):
    r = subprocess.run(["ffmpeg","-v","error"]+(["-ss",str(cut[0]),"-t",str(cut[1]-cut[0])] if cut else [])+["-i",p,"-af",af,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True)
    x = np.frombuffer(r.stdout, np.float32).copy()
    k = np.where(np.abs(x) > .02*np.abs(x).max())[0]
    return x[max(0,k[0]-1500):k[-1]+4000]
FX = {"none":"anull", "phone":"highpass=f=280,lowpass=f=3800,volume=1.5",
      "door":"lowpass=f=1500,aecho=0.8:0.6:60:0.3,volume=1.3",
      "ghost":"aresample=22050,asetrate=22050*0.96,aresample=48000,aecho=0.9:0.8:110|210:0.10|0.05"}
t0, shots, lines, voice = 0.0, [], [], []
for si, sh in enumerate(plan["shots"]):
    end = sh.get("min", 2)
    cur = 0.0
    for li, ln in enumerate(sh.get("lines", [])):
        c = plan["cast"][ln["who"]]; p = "%s/l%d_%d.wav" % (wd, si, li)
        if "file" in ln: x = load("Мәтін/multfilm/"+ln["file"], FX[ln.get("fx","none")], ln["cut"])
        else:
            T.tts_piper(ln.get("speak", ln["text"]), p, c["speaker"], c["speed"]); x = load(p, FX[ln.get("fx","none")])
        x *= .13 / max(1e-3, np.sqrt((x[np.abs(x)>.02]**2).mean())) * c.get("vol",1)
        s = max(cur, ln.get("at", 0)); d = len(x)/SR
        env = [round(float(min(1, np.sqrt((x[int(i*SR/FPS):int((i+1)*SR/FPS)]**2).mean())/.16)),2) for i in range(int(d*FPS))]
        words = ln["text"].split(); tot = sum(len(w)+1.5 for w in words); a = 0; chunks=[]; cc=None
        en = np.array([np.sqrt((x[i:i+480]**2).mean()) for i in range(0,len(x),480)]); vc = np.cumsum(en>.02); vc = vc/max(1,vc[-1])
        at_ = lambda q: float(np.searchsorted(vc,min(q,1))*.01)  # үзілістерді ескереді
        if ln.get("marks"):  # [сөз нөмірі, секунд] — дәл басталу уақыты
            pre=[sum(len(w)+1.5 for w in words[:i])/tot for i in range(len(words))]; mk=[[0,0]]+ln["marks"]
            at_ = lambda q, X=[pre[i] for i,_ in mk]+[1.0], Y=[y for _,y in mk]+[d-.1]: float(np.interp(q,X,Y))
        for k,w in enumerate(words):
            ws = t0+s+at_(a/tot+1e-3); a += len(w)+1.5; we = t0+s+at_(a/tot)
            if cc is None: cc={"s":ws,"w":[]}
            cc["w"].append({"t":w,"s":round(ws,3)}); cc["e"]=round(we,3)
            if len(cc["w"])>=4 or sum(len(z["t"]) for z in cc["w"])>17 or w[-1] in ".?!…": chunks.append(cc); cc=None
        if cc: chunks.append(cc)
        lines.append({"who":ln["who"],"shot":si,"s":round(t0+s,3),"e":round(t0+s+d,3),"env":env,"chunks":chunks,"sub":ln.get("sub",True)})
        voice.append((t0+s, x)); cur = s+d+ln.get("gap",.35); end = max(end, cur + sh.get("tail",.3))
    shots.append({"id":sh["id"],"s":round(t0,3),"e":round(t0+end,3)}); t0 += end
dur = t0; N = int((dur+.5)*SR); v = np.zeros(N,np.float32); f = np.zeros(N,np.float32)
def add(buf,t,x,g=1):
    i=int(t*SR)
    if i<N: n=min(len(x),N-i); buf[i:i+n]+=x[:n]*g
for t,x in voice: add(v,t,x)
X=lambda d: np.arange(int(d*SR))/SR
def smooth(n,k): return np.convolve(rng.standard_normal(n),np.ones(k)/k,"same")*np.sqrt(k)
def ring():
    x=X(1.3); s=np.sin(2*np.pi*880*x)+np.sin(2*np.pi*1108*x); g=np.convolve((np.sin(2*np.pi*11*x)>-.2)*1.,np.ones(480)/480,"same")
    return s*g*np.clip(x/.02,0,1)*np.clip((1.3-x)/.1,0,1)*.09
def knock():
    x=X(.35); return (np.sin(2*np.pi*95*x)*np.exp(-x*22)+.6*np.sin(2*np.pi*210*x)*np.exp(-x*38)+.2*smooth(len(x),24)*np.exp(-x*70))*.6
def step(): x=X(.16); return (np.sin(2*np.pi*75*x)*np.exp(-x*35)+.12*smooth(len(x),20)*np.exp(-x*50))*.22
def heart():
    x=X(.5); b=lambda d:np.where(x>d,np.sin(2*np.pi*52*(x-d))*np.exp(-np.maximum(x-d,0)*16),0); return (b(0)+.7*b(.2))*.55
def breath():
    x=X(1.5); return smooth(len(x),7)*np.sin(np.pi*x/1.5)**2*.035
def ding():
    x=X(.9); return (np.sin(2*np.pi*1320*x)+(x>.12)*np.sin(2*np.pi*1760*x))*np.exp(-x*6)*.13
def creak():
    x=X(2.6); fr=170+90*np.sin(2*np.pi*.35*x)+25*np.sin(2*np.pi*3.1*x); ph=np.cumsum(fr)/SR; p=(ph%1); s=np.exp(-p*9)*np.sin(2*np.pi*(p*7))
    return s*np.sin(np.pi*x/2.6)*(.6+.4*np.sin(2*np.pi*7*x))*.16
def boom(): x=X(2.2); return np.sin(2*np.pi*(38*x+14*(1-np.exp(-x*8))))*np.exp(-x*2)*.75
def click(): x=X(.08); return .25*smooth(len(x),5)*np.exp(-x*80)
def slam():
    x=X(.6); return (np.sin(2*np.pi*70*x)*np.exp(-x*12)+.35*smooth(len(x),14)*np.exp(-x*28))*.75
def buzz():
    x=X(.7); return np.sign(np.sin(2*np.pi*150*x))*(np.sin(2*np.pi*2.8*x)>0)*.05
def car():
    x=X(2.6); e=np.exp(-((x-1.3)/.5)**2); return (np.convolve(rng.standard_normal(len(x)),np.ones(40)/40,"same")*6.3*.16+.1*np.sin(2*np.pi*np.cumsum(95-22*np.tanh((x-1.3)*3))/SR))*e
def pant():
    x=X(.45); return smooth(len(x),9)*np.sin(np.pi*x/.45)**2*.05
def horn():
    x=X(.5); return (np.sin(2*np.pi*415*x)+np.sin(2*np.pi*523*x))*np.clip(x/.03,0,1)*np.clip((.5-x)/.08,0,1)*.05
def cup():
    x=X(.4); return (np.sin(2*np.pi*2300*x)+.6*np.sin(2*np.pi*3710*x))*np.exp(-x*22)*.12
S={k:globals()[k] for k in "car pant horn cup slam buzz ring knock step heart breath ding creak boom click".split()}
cues=[]
for sh,o in zip(plan["shots"],shots):
    for c in sh.get("sfx",[]):
        for at in c["at"]:
            add(f,o["s"]+at,S[c["type"]](),c.get("vol",1)); cues.append({"type":c["type"],"t":round(o["s"]+at,3)})
wind=np.convolve(rng.standard_normal(N),np.ones(220)/220,"same")*(.6+.4*np.sin(2*np.pi*.11*np.arange(N)/SR))*.12
mix=v+f+wind; mix=np.tanh(mix*1.25)*.92
with wave.open(wd+"/mix.wav","wb") as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype(np.int16).tobytes())
json.dump({"dur":round(dur,3),"shots":shots,"lines":lines,"cues":cues},open(wd+"/tl.json","w"),ensure_ascii=False)
for o in shots: print("%-10s %6.2f – %6.2f"%(o["id"],o["s"],o["e"]), [(l["who"],round(l["s"]-o["s"],2),round(l["e"]-o["s"],2)) for l in lines if shots[l["shot"]] is o])
print("жалпы %.1f с"%dur)
