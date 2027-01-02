import sys,os,cv2,subprocess as sp,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import seria1 as Z
t=float(sys.argv[2]) if len(sys.argv)>2 else 12.5
c=cv2.VideoCapture(Z.V);c.set(1,int(t*24));im=c.read()[1]
x,y,w=[int(v) for v in (sys.argv[3].split(",") if len(sys.argv)>3 else (90,30,600))];h=int(w*16/9)
o=cv2.resize(im[y:y+h,x:x+w],(1080,1920),interpolation=cv2.INTER_LANCZOS4);o=cv2.addWeighted(o,1.35,cv2.GaussianBlur(o,(0,0),2),-.35,0).astype(float)
g=np.clip((np.arange(1920)-900)/700,0,1)[:,None,None];o=(o*(1-.8*g)).clip(0,255).astype("uint8");cv2.imwrite(Z.W+"/c.png",o)
S="Montserrat,{0},{1},{1},{2},&H90000000,1,0,0,0,100,100,0,0,{3},{4},{5},5,40,40,0,1"
open(Z.W+"/c.ass","w").write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
+"Style: A,"+S.format(138,"&H00FFFFFF","&H00101010",1,7,3)+"\nStyle: B,"+S.format(58,"&H00FFFFFF","&H002A2AE0",3,18,0)+"\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
+"Dialogue: 0,0:00:00.00,0:00:09.00,A,,0,0,0,,{\\pos(540,1290)}«ЕРТЕҢ КҮЙЕУ\\N{\\c&H0AD6FF&}ӘКЕЛЕМІН!»\nDialogue: 0,0:00:00.00,0:00:09.00,B,,0,0,0,,{\\pos(540,1525)}Жалған күйеу · 1-серия\n")
sp.run(["ffmpeg","-v","error","-y","-i",Z.W+"/c.png","-vf",f"ass={Z.W}/c.ass:fontsdir={Z.FONTS}","-q:v","2","-frames:v","1",sys.argv[1]],check=True)
