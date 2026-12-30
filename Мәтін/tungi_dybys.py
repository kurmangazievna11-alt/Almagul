"""«Түнгі қоңырау»: телефон шырылы + есік қағу + обложка.
Реті: matin.py voice PLAN -> осы скрипт PLAN -> matin.py render PLAN
Жоспарда: "fx": [{"scene": 1, "type": "ring"}, ...] — дыбыс сахнаның соңында, "cover": {...}"""
import json, os, sys, wave
import numpy as np
sys.path.insert(0, ".claude/skills/matin-video/scripts")
import matin as T
from PIL import Image, ImageDraw, ImageFilter
SR = 48000
plan, name, wd, tl = T.load_all(sys.argv[1])
if tl.get("fx_done"):
    sys.exit("алдымен voice қайта іске қосыңыз")
with wave.open(wd + "/voice.wav") as w:
    v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
rng = np.random.default_rng(1)

def ring():
    x = np.arange(int(1.5 * SR)) / SR
    s = np.sin(2*np.pi*880*x) + np.sin(2*np.pi*1108*x) + .3*np.sin(2*np.pi*2217*x)
    g = (np.sin(2*np.pi*11*x) > -.2).astype(np.float32)
    g = np.convolve(g, np.ones(480)/480, "same") * np.clip(x/.02, 0, 1) * np.clip((1.5-x)/.15, 0, 1)
    return s * g * .13

def knock():
    out = np.zeros(int(1.7 * SR), np.float32)
    for t0, a in ((.1, .8), (.48, .85), (.86, 1.)):
        x = np.arange(int(.35 * SR)) / SR
        n = np.convolve(rng.standard_normal(len(x)), np.ones(24)/24, "same")
        s = np.sin(2*np.pi*95*x)*np.exp(-x*22) + .6*np.sin(2*np.pi*210*x)*np.exp(-x*38) + 1.5*n*np.exp(-x*70)
        i = int(t0 * SR); out[i:i+len(x)] += s * a * .6
    d = int(.09 * SR); out[d:] += .22 * out[:-d]
    return out

put, shift = [], 0.0
for fx in sorted(plan["fx"], key=lambda f: f["scene"]):
    s = {"ring": ring, "knock": knock}[fx["type"]]()
    sc = tl["scenes"][fx["scene"]]
    at, d = sc["speech_e"] + .05, len(s) / SR
    i = int(at * SR)
    v = np.concatenate([v[:i], np.zeros(len(s), np.float32), v[i:]])
    sc["e"] = round(sc["e"] + d, 3)
    for n in tl["scenes"][fx["scene"] + 1:]:
        for k in ("s", "e", "speech_e"): n[k] = round(n[k] + d, 3)
        for q in n["words"]: q["s"] = round(q["s"] + d, 3); q["e"] = round(q["e"] + d, 3)
    tl["dur"] = round(tl["dur"] + d, 3)
    put.append((i, s)); print(fx["type"], "%.2f с" % at)
track = np.zeros(len(v) + SR, np.float32)
for i, s in put: track[i:i+len(s)] += s
def save(p, a):
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(a, -.98, .98) * 32767).astype(np.int16).tobytes())
save(wd + "/voice.wav", v); save(plan["music"], track)
tl["fx_done"] = True; T.M.jsave(wd + "/timeline.json", tl)

# обложка
c = plan["cover"]; r = T.Renderer(plan, tl); acc = r.acc
im = Image.fromarray((r.background(3.0)[:, :, ::-1] * .6).astype(np.uint8)).convert("RGBA")
def center(txt, y, px, fill, glow=False, wgt=900):
    f = r.pt.font(px, wgt)
    while f.getlength(txt) > 900: px -= 4; f = r.pt.font(px, wgt)
    x = (1080 - f.getlength(txt)) / 2
    if glow:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).text((x, y), txt, font=f, fill=acc + (255,))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(38)))
    ImageDraw.Draw(im).text((x, y), txt, font=f, fill=fill)
center(c["time"], 480, 300, acc + (255,), True)
y = 890
for l in c["title"]: center(l, y, 190, (255, 255, 255, 255)); y += 190
b = T.render_button(r.pt, c["tag"], acc); im.alpha_composite(b, ((1080 - b.width) // 2, y + 50))
im.convert("RGB").save("Дайын/%s_обложка.jpg" % name, quality=93)
