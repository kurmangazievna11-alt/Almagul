# әдемі обложка: python3 oblozhka1c.py <шығатын файл> <секунд>
import sys,os,cv2,subprocess as sp,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import seria1 as Z
c=cv2.VideoCapture(Z.V);c.set(1,int(float(sys.argv[2])*24));im=c.read()[1]
o=cv2.resize(im,(1080,1920),interpolation=cv2.INTER_LANCZOS4);o=cv2.addWeighted(o,1.3,cv2.GaussianBlur(o,(0,0),2),-.3,0).astype(float)
UP=120;o=np.vstack([o[UP:],np.repeat(o[-1:],UP,0)])
o=255*(o/255)**.93*np.array([.96,1.0,1.04])                       # жылы, жарық реңк
yy,xx=np.mgrid[0:1920,0:1080];v=1-.35*np.clip(np.hypot((xx-540)/760,(yy-700)/1150)-.55,0,1)
g=np.clip((yy-1040)/480,0,1);g=g*g*(3-2*g);k=.90*g
o=o*v[...,None];o=o*(1-k[...,None])+np.array([26,10,34])*k[...,None]  # төменгі жағы қою шие түске ауысады
cv2.imwrite(Z.W+"/c.png",o.clip(0,255).astype("uint8"))
S="Montserrat,{0},{1},{1},{2},&H90000000,1,0,0,0,100,100,0,0,{3},{4},{5},5,40,40,0,1"
open(Z.W+"/c.ass","w").write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
+"Style: A,"+S.format(200,"&H00FFFFFF","&H00180A1E",1,5,3)+"\nStyle: B,"+S.format(62,"&H00FFFFFF","&H002A2AE0",3,16,0)+"\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
+"Dialogue: 0,0:00:00.00,0:00:09.00,A,,0,0,0,,{\\pos(540,1365)}ЖАЛҒАН\\N{\\c&H0AD6FF&}КҮЙЕУ\nDialogue: 0,0:00:00.00,0:00:09.00,B,,0,0,0,,{\\pos(540,1620)}1-серия\n")
sp.run(["ffmpeg","-v","error","-y","-i",Z.W+"/c.png","-vf",f"ass={Z.W}/c.ass:fontsdir={Z.FONTS}","-q:v","2","-frames:v","1",sys.argv[1]],check=True)
