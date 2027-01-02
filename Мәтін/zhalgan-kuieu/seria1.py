# «Жалған күйеу», 1-серия. Қолдану: python3 seria1.py audio|sketch|render <шығатын файл>
import sys,os,subprocess as sp,wave,numpy as np,cv2
H=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(H));W=R+"/.matin/zk";V=W+"/v1.mp4"
FONTS=R+"/.claude/skills/montazh-kz/fonts";SR=48000;FPS=24;VD=481/24;END=2.4;DUR=VD+END
# файл, бастапқы [бас,соңы], видеодағы [бас,соңы], сөздер (бастапқы уақытымен), субтитр бөліктері
P=[("apa1",.05,3.90,.05,3.84,"Бақтияр,|.05 туған|.92 күнің|1.2 құтты|1.46 болсын!|1.78 Отбасың|2.46 аман|3.04 болсын!|3.36",[3,2,3]),
("apa1",4.26,6.50,4.38,6.52,"Ал|4.29 Данаң|4.6 қашан|5.2 тұрмысқа|5.5 шығады?|5.95",[3,2]),
("dana1",.0,1.60,9.90,11.10,"Уф…|.93",[1]),
("dana1",1.85,2.55,11.36,11.98,"Болды!|1.87",[1]),
("dana1",2.82,6.36,12.36,15.70,"Осы|2.85 әңгімені|2.98 тоқтату|3.44 үшін|3.88 ертең|4.22 кешкі|4.54 асқа|4.78 күйеу|5.08 жігітімді|5.35 алып|5.74 келемін!|6.0",[4,3,2,2]),
("dana1",6.60,7.96,16.04,17.44,"Мен|6.63 мұны|6.8 не|7.0 үшін|7.15 айттым?!|7.5",[5]),
("dana1",8.14,10.02,17.58,19.36,"Енді|8.18 күйеу|8.46 жігітті|8.7 қайдан|9.08 табамын?!|9.5",[3,2])]
def dec(f,a,b,d):
    k=(b-a)/d
    r=sp.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(b-a),"-i",f"{H}/{f}.mp3","-af",f"atempo={k:.4f},afade=t=in:d=0.01","-ar",str(SR),"-ac","1","-f","f32le","-"],capture_output=True,check=True)
    return np.frombuffer(r.stdout,np.float32).copy(),k
rng=np.random.default_rng(5);X=lambda d:np.arange(int(d*SR))/SR
def lp(x,n): return np.convolve(x,np.ones(n)/n,"same")
def pluck(m,d=.45,v=1): x=X(d);f=440*2**((m-69)/12);return v*sum(np.sin(2*np.pi*f*h*x)*np.exp(-x*(7+4*h))/h**1.3 for h in range(1,7))
def ding(): x=X(1.6);return sum(np.sin(2*np.pi*f*x)*np.exp(-x*k) for f,k in((1568,3),(3136,5),(4700,8)))*.3
def thud(f=70,d=.5,k=9): x=X(d);return np.sin(2*np.pi*f*x*(1-.25*x/d))*np.exp(-x*k)+lp(rng.standard_normal(len(x)),60)*np.exp(-x*22)*3
def tick(): x=X(.05);return np.sin(2*np.pi*2100*x)*np.exp(-x*120)
def whoosh(d=.4): x=X(d);return lp(rng.standard_normal(len(x)),12)*np.sin(np.pi*x/d)**2*1.2
def wah(): # «уа-уа-уа» түсіп кету
    o=[]
    for i,m in enumerate((62,61,60,59)):
        x=X(.26 if i<3 else .8);f=440*2**((m-69)/12)*(1+.012*np.sin(2*np.pi*6*x)*(i==3));ph=2*np.pi*np.cumsum(f)/SR if np.ndim(f) else 2*np.pi*f*x
        o.append(sum(np.sin(ph*h)/h for h in range(1,7))*np.clip(x/.03,0,1)*np.clip((x[-1]-x)/.08,0,1)*(.6+.4*np.sin(np.pi*x/x[-1])))
    return lp(np.concatenate(o),14)*.5
def audio():
    N=int(DUR*SR);vo=np.zeros(N);mu=np.zeros(N);fx=np.zeros(N)
    def put(b,s,t,v): i=int(t*SR);j=min(N,i+len(s));b[i:j]+=s[:j-i]*v
    for f,a,b,c,d,w_,_ in P:
        s,k=dec(f,a,b,d-c);s/=max(1e-4,np.sqrt((s[np.abs(s)>.02]**2).mean()) if (np.abs(s)>.02).any() else 1);put(vo,s,c,.15*(.6 if w_.startswith("Уф") else 1));print(f"{c:6.2f}-{d:5.2f} x{k:.2f}")
    b=60/112 # пиццикато
    def groove(t0,t1,root,v):
        ch=[(0,4,7),(5,9,12),(7,11,14),(0,4,7)];i=0;t=t0
        while t<t1-.05:
            c=ch[(i//4)%4]
            if i%2==0: put(mu,pluck(root-12+c[0 if i%4==0 else 2],.5),t,v*1.1)
            else:
                for n in c: put(mu,pluck(root+n,.25),t,v*.5)
            if i%8 in(0,3,5,6): put(mu,pluck(root+12+c[(i*2)%3],.4),t+b/2*(i%8==3),v*.8)
            t+=b/1;i+=1
    groove(.1,6.5,60,.055)
    put(fx,ding(),6.62,.16);put(fx,whoosh(),6.72,.25)
    for k in range(4): put(fx,tick(),7.45+k*.55,.10 if k%2 else .14)
    put(mu,thud(55,.9,4),9.87,.10)
    groove(12.3,15.6,57,.045)
    put(fx,thud(95,.35,16),15.95,.5)
    for k in range(7): put(mu,pluck(57+(k%2)*1-12,.3),16.3+k*.4,.07)
    put(fx,whoosh(.35),18.95,.3);put(fx,thud(60,.5,9),19.27,.5);put(fx,lp(rng.standard_normal(int(.25*SR)),25)*np.linspace(1,0,int(.25*SR))**2,19.27,.5)
    put(mu,wah(),VD-.25,.16);put(fx,ding(),VD+1.35,.10)
    e=lp(np.abs(vo),4800);mu*=1-.45*np.clip(e/.05,0,1)
    amb=lp(rng.standard_normal(N),40)*.006;mix=np.tanh((vo+mu+fx+amb)*1.3)*np.clip((DUR-np.arange(N)/SR)/.3,0,1)
    w=wave.open(W+"/mix.wav","wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32000).astype("<i2").tobytes());w.close()
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
def ass():
    L=[]
    for f,a,b,c,d,w,ch in P:
        m=lambda t:c+(t-a)*(d-c)/(b-a);ws=[(x.split("|")[0],m(float(x.split("|")[1]))) for x in w.split()];i=0
        for n in ch:
            g=ws[i:i+n];e=ws[i+n][1] if i+n<len(ws) else d+.12;i+=n
            for k in range(n):
                s=g[k][1];q=g[k+1][1] if k+1<n else e
                L.append(f"Dialogue: 0,{ts(s)},{ts(q)},Sub,,0,0,0,,{{\\pos(540,1390)}}"+" ".join(("{\\c&H0AD6FF&}" if j==k else "{\\c&HFFFFFF&}")+x[0] for j,x in enumerate(g)))
    L.append(f"Dialogue: 1,{ts(0)},{ts(2.3)},Top,,0,0,0,,{{\\pos(540,235)\\fad(150,250)}}Жалған күйеу · 1-серия")
    L.append(f"Dialogue: 1,{ts(VD+.1)},{ts(DUR)},Big,,0,0,0,,{{\\pos(540,850)\\fad(200,0)}}ЖАЛҒАСЫ БАР…")
    L.append(f"Dialogue: 1,{ts(VD+.6)},{ts(DUR)},Sub,,0,0,0,,{{\\pos(540,1030)\\fad(200,0)}}Дана күйеу жігітті\\N{{\\c&H0AD6FF&}}таба ма?")
    S="Montserrat,{0},&H00FFFFFF,&H00FFFFFF,&H00101010,&H90000000,1,0,0,0,100,100,0,0,{1},{2},{3},5,60,60,0,1"
    open(W+"/s.ass","w").write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
     +"Style: Sub,"+S.format(76,1,6,2)+"\nStyle: Top,"+S.format(64,1,5,2)+"\nStyle: Big,"+S.format(112,1,6,3)+"\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"+"\n".join(L)+"\n")
E_=lambda x:(lambda u:u*u*(3-2*u))(min(1,max(0,x)))
def frame(im,t):
    x,y,w=0,0,720
    if 9.86<t<15.82: k=E_((t-12.3)/1.2);x=125+55*k;w=540-40*k;y=50+60*k   # апасының қара киімі көрінбеуі үшін
    h=w*16/9;M=np.float32([[1080/w,0,-x*1080/w],[0,1920/h,-y*1920/h]])
    o=cv2.warpAffine(im,M,(1080,1920),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(o,1.3,cv2.GaussianBlur(o,(0,0),2),-.3,0)
def frames():
    c=cv2.VideoCapture(V);i=0;last=None
    while True:
        ok,im=c.read()
        if not ok: break
        last=frame(im,i/FPS);yield last;i+=1
    bl=cv2.GaussianBlur(last,(0,0),28)
    for k in range(int(round(DUR*FPS))-i): a=min(1,k/8);yield cv2.addWeighted(cv2.addWeighted(last,1-a,bl,a,0),1-.62*a,last,0,0)
def render(out):
    ass();p=sp.Popen(["ffmpeg","-v","error","-n","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1920","-r",str(FPS),"-i","-","-i",W+"/mix.wav","-vf",f"ass={W}/s.ass:fontsdir={FONTS}","-af","loudnorm=I=-15:TP=-1.5,aresample=48000,alimiter=limit=0.84:level=false","-c:v","libx264","-preset","fast","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart","-shortest",out],stdin=sp.PIPE)
    for f in frames(): p.stdin.write(f.tobytes())
    p.stdin.close();sys.exit(p.wait())
if __name__=="__main__": audio() if sys.argv[1]=="audio" else render(sys.argv[2])
