"""reel_kit: build short motion-design pieces (intros, stings, promos) on a BPM grid with HyperFrames + GSAP.

    from reel_kit import Reel
    r = Reel(tokens, out_dir, bpm=128, beats=32, fps=60, name="BRAND", tag="CHANNEL INTRO")
    r.section(0, "PLAY"); r.bounce_dot(0, 4); ...
    r.cue(4, "hit"); r.write(); r.render(); r.audio(); r.mux("final.mp4")

Every time argument is in BEATS (floats allowed). Layers are HTML strings with data-start/data-duration so HyperFrames
shows them only in their window; all motion lives on one paused GSAP timeline; per-frame logic (timecode, canvas,
glitch jitter, counters) runs in tick functions driven by the timeline clock, so any frame can be rendered on its own.
See SKILL.md for the method.
"""
import html as _html
import json
import os
import shutil
import subprocess

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
GSAP = os.path.join(REPO, "doc_video", "node_modules", "gsap", "dist", "gsap.min.js")
HF_PREFIX = os.path.join(REPO, "doc_video")


def esc(t):
    return _html.escape(str(t))


class Reel:
    def __init__(self, tokens, out_dir, bpm=128, beats=32, fps=60, w=1920, h=1080, name="BRAND", tag="MOTION REEL"):
        self.t, self.out, self.bpm, self.beats, self.fps, self.W, self.H = tokens, out_dir, bpm, beats, fps, w, h
        self.name, self.tag = name, tag
        self.beat = 60.0 / bpm
        self.dur = round(beats * self.beat, 4)
        self.els, self.jsl, self.ticks, self.cues, self.sections, self.css = [], [], [], [], [], []
        self.hf = os.path.join(out_dir, "hf")
        self.mdir = os.path.join(self.hf, "media")
        os.makedirs(self.mdir, exist_ok=True)
        self._n = 0
        self._z = 10

    # ------------------------------------------------------------------ basics
    def s(self, b):
        return round(b * self.beat, 4)

    def nid(self, p="e"):
        self._n += 1
        return f"{p}{self._n}"

    def z(self):
        self._z += 1
        return self._z

    def media(self, path, name=None):
        name = name or os.path.basename(path)
        shutil.copy(path, os.path.join(self.mdir, name))
        return "media/" + name

    def add(self, h):
        self.els.append(h)

    def js(self, code):
        self.jsl.append(code)

    def tick(self, body):
        """JS body run every frame with `t` = absolute seconds and `b` = beats."""
        self.ticks.append(body)

    def cue(self, b, kind, gain=1.0):
        self.cues.append((self.s(b), kind, gain))

    def style(self, css):
        self.css.append(css)

    def layer(self, b0, b1, inner, cls="", style="", lid=None):
        lid = lid or self.nid("L")
        d = max(0.001, self.s(b1) - self.s(b0))
        self.add(f'<div id="{lid}" class="clip layer {cls}" data-start="{self.s(b0)}" data-duration="{round(d, 4)}" '
                 f'style="z-index:{self.z()};{style}">{inner}</div>')
        return lid

    def tw(self, sel, frm, to, b, dur_b=None, dur=None, ease="expo.out", extra=""):
        d = dur if dur is not None else self.s(dur_b if dur_b is not None else 1)
        f = json.dumps(frm) if isinstance(frm, dict) else frm
        tt = dict(to) if isinstance(to, dict) else None
        if tt is not None:
            tt.setdefault("duration", round(d, 4))
            tt.setdefault("ease", ease)
            to_s = json.dumps(tt)[:-1] + (("," + extra) if extra else "") + "}"
        else:
            to_s = to
        if frm is None:
            self.js(f'tl.to("{sel}",{to_s},{self.s(b)})')
        else:
            self.js(f'tl.fromTo("{sel}",{f},{to_s},{self.s(b)})')

    def section(self, b, label, light=False):
        self.sections.append((self.s(b), f"{len(self.sections) + 1:02d} \u2014 {label}", light))

    def flash(self, b, color="#fff", peak=0.9, dur=0.12):
        i = self.nid("fl")
        self.add(f'<div id="{i}" class="flash" style="background:{color}"></div>')
        self.js(f'tl.fromTo("#{i}",{{opacity:{peak}}},{{opacity:0,duration:{dur},ease:"power2.out",immediateRender:false}},{self.s(b)})')
        self.js(f'tl.set("#{i}",{{opacity:0}},0)')

    def shake(self, b, amp=10, dur_b=0.5):
        self.js(f'tl.fromTo("#cam",{{x:{amp},y:{-amp * 0.6}}},{{x:0,y:0,duration:{self.s(dur_b)},ease:"elastic.out(1,0.3)",immediateRender:false}},{self.s(b)})')

    def letters(self, text, cls="ch"):
        return "".join(f'<span class="{cls}">{esc(c) if c != " " else "&nbsp;"}</span>' for c in text)

    # ------------------------------------------------------------------ frame types
    def bounce_dot(self, b0, b1, y_line=640, ignite_b=None):
        """Accent dot drops, squashes on a hairline, bounces with a data readout; the line ignites into a bar."""
        T = self.t
        lid = self.nid("bd")
        inner = (f'<div class="bdline" id="{lid}l" style="top:{y_line}px"></div>'
                 f'<div class="bdbar" id="{lid}b" style="top:{y_line - 3}px"></div>'
                 f'<div class="bdring" id="{lid}r" style="top:{y_line - 22}px"></div>'
                 f'<div class="bddot" id="{lid}d"></div><div class="bdread mono" id="{lid}t"></div>')
        self.layer(b0, b1, inner, style=f"background:{T['bg']}")
        top = y_line - 34
        seq = [(-420, top, 0.75, "power2.in"), (top, top - 300, 0.5, "power2.out"), (-1, top, 0.45, "power2.in"),
               (top, top - 150, 0.35, "power2.out"), (-1, top, 0.32, "power2.in"), (top, top - 60, 0.22, "power2.out"),
               (-1, top, 0.2, "power2.in")]
        t = self.s(b0) + 0.05
        self.js(f'tl.set("#{lid}d",{{y:-420,x:{self.W / 2 - 17}}},0)')
        for k, (y0, y1, d_b, e) in enumerate(seq):
            d = self.s(d_b)
            self.js(f'tl.to("#{lid}d",{{y:{y1},duration:{d:.3f},ease:"{e}"}},{t:.3f})')
            if e == "power2.in":  # squash on contact
                self.js(f'tl.to("#{lid}d",{{scaleX:1.45,scaleY:0.6,duration:0.05,yoyo:true,repeat:1,transformOrigin:"50% 100%"}},{t + d:.3f})')
                self.js(f'tl.fromTo("#{lid}r",{{scale:0.4,opacity:0.9}},{{scale:1.6,opacity:0,duration:0.45,ease:"expo.out"}},{t + d:.3f})')
                self.cues.append((round(t + d, 3), "boop", 1.0 - 0.18 * k / 2))
            else:
                self.js(f'tl.fromTo("#{lid}d",{{scaleX:0.8,scaleY:1.3}},{{scaleX:1,scaleY:1,duration:{d:.3f},ease:"power2.out",transformOrigin:"50% 100%"}},{t:.3f})')
            t += d
        ib = ignite_b if ignite_b is not None else b1 - 0.6
        self.tw(f"#{lid}b", {"scaleX": 0}, {"scaleX": 1}, ib, dur=self.s(0.45), ease="expo.inOut")
        self.tw(f"#{lid}l", {"opacity": 0, "scaleX": 0.2}, {"opacity": 1, "scaleX": 1}, b0, dur=self.s(1.2), ease="expo.out")
        self.cue(ib, "riser_short", 0.8)
        self.tick(f'''{{const d=document.getElementById("{lid}d");if(d&&t<{self.s(b1)}){{const y=gsap.getProperty(d,"y"),x=gsap.getProperty(d,"x");
          const r=document.getElementById("{lid}t");r.style.transform=`translate(${{x+46}}px,${{y-70}}px)`;
          r.innerHTML=`POS&nbsp;&nbsp;${{(x+17).toFixed(1)}}&nbsp;&nbsp;${{(y+17).toFixed(1)}}<br>SCL&nbsp;&nbsp;${{(gsap.getProperty(d,"scaleX")*100).toFixed(0)}}%&nbsp;&nbsp;${{(gsap.getProperty(d,"scaleY")*100).toFixed(0)}}%<br>VEL&nbsp;&nbsp;${{(Math.sin(t*9)*900+1200).toFixed(0)}} px/s`;}}}}''')

    def kinetic_word(self, b0, b1, text, size=230, color=None, italic=False, select=None, assemble=False, y=None,
                     font=None, bg=None):
        """One word, letters rising out of a mask; optional selection box (label text) and scattered assembly."""
        T = self.t
        color = color or T["ink"]
        i = self.nid("kw")
        fam = font or (T["italic"] if italic else T["display"])
        ital = "italic" if italic else "normal"
        sel = ""
        if select:
            hs = "".join(f'<i class="hd" style="{p}"></i>' for p in
                         ("left:-7px;top:-7px", "right:-7px;top:-7px", "left:-7px;bottom:-7px", "right:-7px;bottom:-7px",
                          "left:calc(50% - 6px);top:-7px", "left:calc(50% - 6px);bottom:-7px", "left:-7px;top:calc(50% - 6px)",
                          "right:-7px;top:calc(50% - 6px)"))
            sel = f'<div class="selbox" id="{i}s">{hs}<div class="sellab mono" id="{i}sl">{esc(select)}</div></div>'
        top = f"top:{y}px;transform:translateY(-50%)" if y is not None else "top:50%;transform:translateY(-54%)"
        inner = (f'<div class="kwrap" style="{top}"><span class="kwb"><div class="kw" id="{i}" style="font-family:{fam};font-style:{ital};'
                 f'font-size:{size}px;color:{color}">{self.letters(text)}</div>{sel}</span></div>')
        self.layer(b0, b1, inner, style=f"background:{bg}" if bg else "")
        if assemble:
            self.js(f'tl.fromTo("#{i} .ch",{{yPercent:(k)=>[-120,90,-60,140,-90,60,-140,110][k%8],xPercent:(k)=>[30,-40,20,-60,50,-20,40,-30][k%8],opacity:0}},'
                    f'{{yPercent:0,xPercent:0,opacity:1,duration:{self.s(0.9)},ease:"expo.out",stagger:0.025}},{self.s(b0)})')
        else:
            self.js(f'tl.fromTo("#{i} .ch",{{yPercent:115}},{{yPercent:0,duration:{self.s(0.8)},ease:"expo.out",stagger:0.022}},{self.s(b0)})')
        self.js(f'tl.fromTo("#{i}",{{scale:1}},{{scale:1.05,duration:{self.s(b1 - b0)},ease:"none"}},{self.s(b0)})')
        if select:
            self.tw(f"#{i}s", {"opacity": 0, "scale": 1.08}, {"opacity": 1, "scale": 1}, b0 + 0.35, dur=0.25, ease="power3.out")
            self.cue(b0 + 0.35, "click", 0.5)
        return i

    def word_wall(self, b0, b1, word, invert_b=None, fill_rows=(2, 6), rot=-8, size=118, center=None):
        """Outlined repeated word, rows drifting opposite ways; inverts to dark with accent rows on invert_b."""
        T = self.t
        i = self.nid("ww")
        rows = "".join(f'<div class="wrow" id="{i}r{k}">{(esc(word) + "&nbsp;") * 14}</div>' for k in range(14))
        c = ""
        if center:
            c = (f'<div class="kwrap" style="top:50%;transform:translateY(-54%)"><div class="kw" id="{i}c" style="font-family:{T["display"]};'
                 f'font-size:230px;color:{T["ink"]}">{esc(center)}</div></div>')
        inner = f'<div class="wwall" id="{i}w" style="font-family:{T["display"]};font-size:{size}px;transform:rotate({rot}deg) scale(1.25)">{rows}</div>{c}'
        lid = self.layer(b0, b1, inner, style=f"background:{T['paper']}")
        for k in range(14):
            dx = 260 if k % 2 else -260
            self.js(f'tl.fromTo("#{i}r{k}",{{x:{-dx}}},{{x:{dx},duration:{self.s(b1 - b0)},ease:"none"}},{self.s(b0)})')
        self.js(f'tl.fromTo("#{i}w",{{opacity:0,scale:1.6}},{{opacity:1,scale:1.25,duration:{self.s(0.7)},ease:"expo.out"}},{self.s(b0)})')
        if invert_b is not None:
            self.js(f'tl.to("#{lid}",{{backgroundColor:"{T["bg"]}",duration:0.08}},{self.s(invert_b)})')
            self.js(f'tl.to("#{i}w .wrow",{{color:"transparent",webkitTextStroke:"2px rgba(255,255,255,.28)",duration:0.08}},{self.s(invert_b)})')
            for r in fill_rows:
                self.js(f'tl.to("#{i}r{r}",{{color:"{T["accent"]}",webkitTextStroke:"0px transparent",duration:0.08}},{self.s(invert_b)})')
            if center:
                self.js(f'tl.to("#{i}c",{{color:"#fff",textShadow:"0 0 40px rgba(255,255,255,.35)",duration:0.08}},{self.s(invert_b)})')
            self.cue(invert_b, "hit", 0.9)
        return i

    def dots(self, b0, b1, n=8, gap=64):
        T = self.t
        i = self.nid("dt")
        ds = "".join(f'<i class="adot" style="left:{self.W / 2 - (n - 1) * gap / 2 + k * gap - 14}px"></i>' for k in range(n))
        self.layer(b0, b1, f'<div id="{i}">{ds}</div>', style=f"background:{T['bg']}")
        self.js(f'tl.fromTo("#{i} .adot",{{scale:0}},{{scale:1,duration:{self.s(0.5)},ease:"back.out(3)",stagger:0.03}},{self.s(b0)})')
        self.js(f'tl.to("#{i} .adot",{{y:(k)=>k%2?-10:10,duration:{self.s(0.25)},yoyo:true,repeat:3,ease:"sine.inOut"}},{self.s(b0 + 0.5)})')

    def shape_grid(self, b0, b1, shape_a, shape_b, cols=16, rows=9, gap=120, sweep_b=None, morph_b=None, spin_b=None):
        """Field of brand shapes: ripple in from centre, colour sweep, morph a→b, then rotate + zoom out of frame."""
        T = self.t
        i = self.nid("sg")
        cells = []
        x0 = self.W / 2 - (cols - 1) * gap / 2
        y0 = self.H / 2 - (rows - 1) * gap / 2
        for r in range(rows):
            for c in range(cols):
                cells.append(f'<div class="cell" style="left:{x0 + c * gap}px;top:{y0 + r * gap}px"><div class="sa">{shape_a}</div>'
                             f'<div class="sb">{shape_b}</div></div>')
        lid = self.layer(b0, b1, f'<div class="grid" id="{i}">{"".join(cells)}</div>', style=f"background:{T['bg']}")
        g = f'{{grid:[{rows},{cols}],from:"center",amount:{self.s(0.9)}}}'
        self.js(f'tl.fromTo("#{i} .sa",{{scale:0,rotation:-90}},{{scale:1,rotation:0,duration:{self.s(0.8)},ease:"back.out(2)",stagger:{g}}},{self.s(b0)})')
        self.js(f'tl.set("#{i} .sb",{{scale:0}},0)')
        if sweep_b is not None:
            gs = f'{{grid:[{rows},{cols}],from:"start",amount:{self.s(0.8)}}}'
            self.js(f'tl.to("#{i} .sa",{{scale:0.55,rotation:180,duration:{self.s(0.5)},ease:"power3.inOut",stagger:{gs},yoyo:true,repeat:1}},{self.s(sweep_b)})')
            self.js(f'tl.to("#{lid}",{{backgroundColor:"{T["accent"]}",duration:0.06}},{self.s(sweep_b + 0.5)})')
            self.js(f'tl.to("#{lid}",{{backgroundColor:"{T["bg"]}",duration:0.06}},{self.s(sweep_b + 1.0)})')
            self.cue(sweep_b, "sweep", 0.7)
        if morph_b is not None:
            self.js(f'tl.to("#{i} .sa",{{scale:0,duration:{self.s(0.4)},ease:"power3.in",stagger:{g}}},{self.s(morph_b)})')
            self.js(f'tl.fromTo("#{i} .sb",{{scale:0,rotation:-180}},{{scale:1,rotation:0,duration:{self.s(0.7)},ease:"back.out(2)",stagger:{g}}},{self.s(morph_b + 0.3)})')
            self.cue(morph_b, "hit", 0.7)
        if spin_b is not None:
            self.js(f'tl.to("#{i}",{{rotation:28,scale:1.9,duration:{self.s(b1 - spin_b)},ease:"power3.in"}},{self.s(spin_b)})')
            self.js(f'tl.to("#{i}",{{filter:"blur(6px)",duration:{self.s(0.3)},ease:"power2.in"}},{self.s(b1 - 0.3)})')
            self.cue(b1 - 0.5, "whoosh", 0.9)

    def particles(self, b0, b1, n=1400, ring=260, colors=None, seed=3):
        """Canvas particles: burst from centre, swirl, then condense into a ring (match-cut into a circle/logo)."""
        T = self.t
        colors = colors or [T["accent"], "#ffffff", T["accent2"]]
        i = self.nid("pc")
        self.layer(b0, b1, f'<canvas id="{i}" width="{self.W}" height="{self.H}" style="position:absolute;inset:0"></canvas>',
                   style=f"background:{T['bg']}")
        t0, t1 = self.s(b0), self.s(b1)
        self.tick(f'''if(t>={t0}&&t<{t1}){{const c=document.getElementById("{i}"),x=c.getContext("2d");x.clearRect(0,0,{self.W},{self.H});
          let s={seed};const R=()=>(s=(s*16807)%2147483647)/2147483647;const p=(t-{t0})/({t1 - t0});const cols={json.dumps(colors)};
          for(let k=0;k<{n};k++){{const a0=R()*6.283,sp=R(),r0=40+sp*700,cl=cols[k%cols.length];
            const burst=Math.min(1,p/0.35),cond=Math.max(0,(p-0.45)/0.55),e=1-Math.pow(1-burst,3),ec=cond*cond*(3-2*cond);
            const rr=(r0*e)*(1-ec)+{ring}*(0.94+0.12*R())*ec, aa=a0+p*(1.5+sp*2.5);
            const px={self.W / 2}+Math.cos(aa)*rr, py={self.H / 2}+Math.sin(aa)*rr*(1-0.0*ec);
            x.fillStyle=cl;x.globalAlpha=0.35+0.65*R();x.fillRect(px,py,2.2+R()*2,2.2+R()*2);}}x.globalAlpha=1;}}''')
        self.cue(b0, "burst", 0.8)

    def stripes_target(self, b0, b1, inner_html=""):
        T = self.t
        i = self.nid("op")
        st = f"repeating-linear-gradient(45deg,{T['accent']} 0 38px,{T['bg']} 38px 76px)"
        tg = f"repeating-linear-gradient(-45deg,{T.get('target_stripe', '#fff')} 0 20px,transparent 20px 40px)"
        inner = (f'<div class="opbg" id="{i}b" style="background:{st}"></div>'
                 f'<div class="opt" id="{i}t"><div class="opr" style="background:{tg};background-color:{T["accent2"]}"></div>'
                 f'<div class="opr" style="inset:22%;background:{st}"></div><div class="opr" style="inset:36%;background:{tg};background-color:{T["accent2"]}"></div>'
                 f'<div class="opin">{inner_html}</div></div>')
        self.layer(b0, b1, inner)
        self.js(f'tl.fromTo("#{i}b",{{backgroundPosition:"0px 0px"}},{{backgroundPosition:"216px 0px",duration:{self.s(b1 - b0)},ease:"none"}},{self.s(b0)})')
        self.js(f'tl.fromTo("#{i}t",{{scale:0.6,rotation:-30}},{{scale:1,rotation:15,duration:{self.s(b1 - b0)},ease:"expo.out"}},{self.s(b0)})')
        self.cue(b0, "hit", 0.9)

    def glitch_word(self, b0, b1, word, size=250, field=None, ink="#fff"):
        T = self.t
        field = field or T["accent"]
        i = self.nid("gw")
        bars = "".join(f'<i class="gbar" id="{i}g{k}"></i>' for k in range(7))
        inner = (f'<div class="gwrap" style="font-family:{T["display"]};font-size:{size}px">'
                 f'<div class="gw g1" id="{i}a" style="color:{T["bg"]}">{esc(word)}</div><div class="gw g2" id="{i}b" style="color:#fff;opacity:.55">{esc(word)}</div>'
                 f'<div class="gw" id="{i}c" style="color:{ink}">{esc(word)}</div></div>{bars}')
        self.layer(b0, b1, inner, style=f"background:{field}")
        t0, t1 = self.s(b0), self.s(b1)
        self.tick(f'''if(t>={t0}&&t<{t1}){{const f=Math.floor(t*{self.fps});let s=f*9301+49297;const R=()=>((s=(s*233280+49297)%2147483647)/2147483647);
          const a=document.getElementById("{i}a"),b=document.getElementById("{i}b"),c=document.getElementById("{i}c");
          const j=(f%5<2)?1:0.25;a.style.transform=`translate(${{(R()-.5)*40*j}}px,${{(R()-.5)*10*j}}px)`;b.style.transform=`translate(${{(R()-.5)*50*j}}px,0)`;
          const y1=R()*80,y2=Math.min(100,y1+5+R()*20);c.style.clipPath=(f%3==0)?`inset(${{y1}}% 0 ${{100-y2}}% 0)`:"none";
          c.style.transform=(f%3==0)?`translateX(${{(R()-.5)*90}}px)`:"none";
          for(let k=0;k<7;k++){{const g=document.getElementById("{i}g"+k);g.style.top=(R()*100)+"%";g.style.height=(2+R()*26)+"px";g.style.left=(R()*60)+"%";g.style.width=(10+R()*50)+"%";g.style.opacity=R()>.4?0.85:0;g.style.background=k%2?"#fff":"{T['bg']}";}}}}''')
        self.cue(b0, "glitch", 1.0)

    def kaleido(self, b0, b1, shapes, arms=12):
        T = self.t
        i = self.nid("kd")
        parts = []
        for a in range(arms):
            ang = 360 / arms * a
            for k, sh in enumerate(shapes):
                r = 140 + k * 150
                parts.append(f'<div class="kd" style="transform:rotate({ang}deg) translateY(-{r}px) rotate({-ang}deg)">{sh}</div>')
        self.layer(b0, b1, f'<div class="kring" id="{i}">{"".join(parts)}</div><div class="kring" id="{i}x" style="transform:scale(.5)">{"".join(parts[:arms])}</div>',
                   style=f"background:{T['bg']}")
        self.js(f'tl.fromTo("#{i}",{{rotation:0,scale:1.3}},{{rotation:60,scale:1,duration:{self.s(b1 - b0)},ease:"power2.out"}},{self.s(b0)})')
        self.js(f'tl.fromTo("#{i}x",{{rotation:0}},{{rotation:-90,duration:{self.s(b1 - b0)},ease:"power2.out"}},{self.s(b0)})')
        self.cue(b0, "hit", 0.8)

    def noise(self, b0, b1, colors=None):
        T = self.t
        colors = colors or [T["accent"], "#ffffff", T["bg"], T["accent2"], "#7a7a7a"]
        i = self.nid("nz")
        self.layer(b0, b1, f'<canvas id="{i}" width="240" height="135" style="position:absolute;inset:0;width:100%;height:100%;image-rendering:pixelated"></canvas>')
        t0, t1 = self.s(b0), self.s(b1)
        self.tick(f'''if(t>={t0}&&t<{t1}){{const c=document.getElementById("{i}"),x=c.getContext("2d");let s=Math.floor(t*{self.fps})*7919+13;
          const R=()=>((s=(s*48271)%2147483647)/2147483647);const cl={json.dumps(colors)};
          for(let y=0;y<135;y++)for(let k=0;k<240;k++){{x.fillStyle=cl[Math.floor(R()*cl.length)];x.fillRect(k,y,1,1);}}}}''')
        self.cue(b0, "static", 1.0)

    def lockup(self, b0, b1, word, left, right, tagline="", extra="", dot_html=None, mark=None):
        """Calm ending: wordmark + accent dot, hairline rule, mono metadata, tagline, optional extra (button, row)."""
        T = self.t
        i = self.nid("lk")
        dot = dot_html or f'<span class="lkdot" id="{i}d"></span>'
        inner = (f'<div class="lk" id="{i}"><div class="lkword" id="{i}w">' + (mark if mark else f'<span class="lkw">{self.letters(word, "lc")}</span>{dot}') + '</div>'
                 f'<div class="lkrule" id="{i}r"></div><div class="lkmeta mono"><span id="{i}l">{esc(left)}</span><span id="{i}rt">{esc(right)}</span></div>'
                 f'{extra}<div class="lktag mono" id="{i}t">{esc(tagline)}</div></div>')
        self.layer(b0, b1, inner, cls="dotgrid", style=f"background:{T['bg']}")
        self.js(f'tl.fromTo("#{i}w .lc",{{opacity:0,yPercent:40,filter:"blur(14px)"}},{{opacity:1,yPercent:0,filter:"blur(0px)",duration:{self.s(1)},ease:"expo.out",stagger:0.03}},{self.s(b0)})')
        self.js(f'tl.fromTo("#{i}w",{{scale:1.06}},{{scale:1,duration:{self.s(b1 - b0)},ease:"power2.out"}},{self.s(b0)})')
        self.js(f'tl.fromTo("#{i}r",{{scaleX:0}},{{scaleX:1,duration:{self.s(1)},ease:"expo.inOut"}},{self.s(b0 + 0.6)})')
        self.js(f'tl.fromTo("#{i} .lkmeta span",{{opacity:0,y:12}},{{opacity:1,y:0,duration:{self.s(0.8)},ease:"power3.out",stagger:{self.s(0.25)}}},{self.s(b0 + 1)})')
        self.js(f'tl.fromTo("#{i}t",{{opacity:0}},{{opacity:1,duration:{self.s(1)}}},{self.s(b0 + 2)})')
        if dot_html is None and not mark:
            self.js(f'tl.fromTo("#{i}d",{{scale:0}},{{scale:1,duration:{self.s(0.6)},ease:"back.out(3)"}},{self.s(b0 + 0.8)})')
        self.cue(b0, "impact", 1.0)
        return i

    # ------------------------------------------------------------------ HUD + page
    def _hud(self):
        T = self.t
        secs = json.dumps(self.sections)
        segs = "".join(f'<i class="hseg" style="left:{s[0] / self.dur * 100:.3f}%"></i>' for s in self.sections[1:])
        h = (f'<div class="hud" id="hud"><i class="hc tl"></i><i class="hc tr"></i><i class="hc bl"></i><i class="hc br"></i>'
             f'<div class="hm h1 mono">{esc(self.name)}&nbsp;&nbsp;/&nbsp;&nbsp;{esc(self.tag)}</div>'
             f'<div class="hm h2 mono"><b class="rec"></b>{self.W}\u00d7{self.H}&nbsp;&nbsp;\u00b7&nbsp;&nbsp;{self.fps}P&nbsp;&nbsp;\u00b7&nbsp;&nbsp;{self.bpm} BPM</div>'
             f'<div class="hm h3 mono" id="htc">TC 00:00:00:00</div><div class="hm h4 mono" id="hsec"></div>'
             f'<div class="hbar"><div class="htrack"></div><div class="hfill" id="hfill"></div>{segs}<i class="hknob" id="hknob"></i></div></div>')
        self.tick(f'''{{const S={secs};let k=0;for(let j=0;j<S.length;j++)if(t>=S[j][0]-1e-4)k=j;
          const f=Math.floor(t*{self.fps}+1e-6),ss=Math.floor(f/{self.fps}),ff=f%{self.fps};const p2=n=>String(n).padStart(2,"0");
          document.getElementById("htc").textContent=`TC 00:00:${{p2(ss)}}:${{p2(ff)}}`;document.getElementById("hsec").textContent=S[k][1];
          document.getElementById("hud").classList.toggle("light",!!S[k][2]);const p=t/{self.dur};
          document.getElementById("hfill").style.transform=`scaleX(${{p}})`;document.getElementById("hknob").style.left=(p*100)+"%";}}''')
        return h

    def base_css(self):
        T = self.t
        ff = "".join(f'@font-face{{font-family:"{fam}";src:url("{self.media(path)}");font-weight:{wt};font-style:{st}}}\n'
                     for fam, path, wt, st in T["fontfiles"])
        return ff + f"""
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:#000;overflow:hidden}}
#root{{position:relative;width:{self.W}px;height:{self.H}px;overflow:hidden;background:{T['bg']};font-family:{T['ui']};color:{T['ink_dark']}}}
#cam{{position:absolute;inset:0}}
.layer{{position:absolute;inset:0;overflow:hidden}}
.mono{{font-family:{T['mono']};letter-spacing:.18em;text-transform:uppercase}}
.flash{{position:absolute;inset:0;opacity:0;z-index:880;pointer-events:none}}
.dotgrid{{background-image:radial-gradient(rgba(255,255,255,.07) 1.4px,transparent 1.6px)!important;background-size:56px 56px!important}}
.grain{{position:absolute;inset:-40px;z-index:870;pointer-events:none;opacity:.07;mix-blend-mode:overlay;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='220' height='220'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>")}}
.vig{{position:absolute;inset:0;z-index:869;pointer-events:none;background:radial-gradient(ellipse at center,transparent 55%,rgba(0,0,0,.45) 100%)}}
.hud{{position:absolute;inset:0;z-index:900;pointer-events:none;color:rgba(255,255,255,.85);--hc:rgba(255,255,255,.85)}}
.hud.light{{color:rgba(15,15,15,.8);--hc:rgba(15,15,15,.75)}}
.hc{{position:absolute;width:30px;height:30px;border-color:var(--hc);border-style:solid;border-width:0}}
.hc.tl{{left:36px;top:36px;border-left-width:2px;border-top-width:2px}}.hc.tr{{right:36px;top:36px;border-right-width:2px;border-top-width:2px}}
.hc.bl{{left:36px;bottom:36px;border-left-width:2px;border-bottom-width:2px}}.hc.br{{right:36px;bottom:36px;border-right-width:2px;border-bottom-width:2px}}
.hm{{position:absolute;font-size:16px;font-weight:500;white-space:nowrap}}
.h1{{left:72px;top:66px}}.h2{{right:72px;top:66px;display:flex;align-items:center;gap:0}}.h3{{left:72px;bottom:62px}}.h4{{right:72px;bottom:62px}}
.rec{{display:inline-block;width:9px;height:9px;border-radius:50%;background:{T['accent']};margin-right:14px}}
.hbar{{position:absolute;left:640px;right:640px;bottom:68px;height:4px}}
.htrack{{position:absolute;inset:0;background:var(--hc);opacity:.25}}
.hfill{{position:absolute;inset:0;background:linear-gradient(90deg,{T['accent']},{T['accent2']});transform-origin:left;transform:scaleX(0)}}
.hseg{{position:absolute;top:-1px;width:4px;height:6px;margin-left:-2px;background:{T['bg']}}}
.hud.light .hseg{{background:{T['paper']}}}
.hud.light .hfill,.hud.light .hknob,.hud.light .rec{{background:{T.get('light_accent', T['accent'])}}}
.hknob{{position:absolute;top:50%;width:14px;height:14px;margin:-7px 0 0 -7px;border-radius:50%;background:{T['accent']}}}
.bdline{{position:absolute;left:410px;right:410px;height:2px;background:repeating-linear-gradient(90deg,rgba(255,255,255,.35) 0 2px,transparent 2px 22px),rgba(255,255,255,.12);transform-origin:center}}
.bdbar{{position:absolute;left:0;right:0;height:8px;background:linear-gradient(90deg,{T['accent']},{T['accent2']});box-shadow:0 0 30px {T['accent']},0 0 80px {T['accent']};transform-origin:center;transform:scaleX(0)}}
.bdring{{position:absolute;left:calc(50% - 90px);width:180px;height:44px;border:2px solid rgba(255,255,255,.5);border-radius:50%;opacity:0}}
.bddot{{position:absolute;left:0;top:0;width:34px;height:34px;border-radius:50%;background:{T['accent']};box-shadow:0 0 24px {T['accent']},0 0 60px {T['accent']}}}
.bdread{{position:absolute;left:0;top:0;font-size:12px;line-height:1.6;color:rgba(255,255,255,.55);letter-spacing:.08em;border-left:1px solid rgba(255,255,255,.4);padding-left:10px}}
.kwrap{{position:absolute;left:0;right:0;text-align:center}}
.kw{{position:relative;display:inline-block;font-weight:700;letter-spacing:-0.03em;line-height:1;overflow:hidden;padding:0 .06em .2em;text-transform:none}}
.kw .ch{{display:inline-block}}
.kwb{{position:relative;display:inline-block}}
.selbox{{position:absolute;inset:-6px -18px 2px;border:2px solid {T.get('select', T['accent'])}}}
.selbox .hd{{position:absolute;width:12px;height:12px;background:#fff;border:2px solid {T.get('select', T['accent'])}}}
.sellab{{position:absolute;left:-2px;top:-34px;font-size:14px;color:{T.get('select', T['accent'])};letter-spacing:.12em;white-space:nowrap}}
.wwall{{position:absolute;left:-400px;right:-400px;top:-260px;bottom:-260px;display:flex;flex-direction:column;justify-content:center;font-weight:700;line-height:1.02;letter-spacing:-0.02em}}
.wrow{{white-space:nowrap;color:transparent;-webkit-text-stroke:2px rgba(15,15,15,.3)}}
.adot{{position:absolute;top:calc(50% - 14px);width:28px;height:28px;border-radius:50%;background:{T['accent']};box-shadow:0 0 20px {T['accent']}}}
.grid{{position:absolute;inset:0;transform-origin:center}}
.cell{{position:absolute;width:0;height:0}}
.cell .sa,.cell .sb{{position:absolute;left:0;top:0;transform-origin:0 0}}
.opbg{{position:absolute;inset:-200px}}
.opt{{position:absolute;left:calc(50% - 300px);top:calc(50% - 300px);width:600px;height:600px}}
.opr{{position:absolute;inset:0;border-radius:50%}}
.opin{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center}}
.gwrap{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-weight:700;letter-spacing:-0.03em}}
.gw{{position:absolute;line-height:1}}
.gbar{{position:absolute;display:block}}
.kring{{position:absolute;left:50%;top:50%;width:0;height:0}}
.kd{{position:absolute;left:0;top:0}}
.lk{{position:absolute;left:0;right:0;top:50%;transform:translateY(-56%);display:flex;flex-direction:column;align-items:center}}
.lkword{{position:relative;display:flex;align-items:flex-end;font-family:{T['display']};font-weight:700;font-size:200px;letter-spacing:-0.03em;line-height:.9;color:#fff;
  text-shadow:{T.get('lock_shadow', '-2px 0 rgba(255,0,60,.45),2px 0 rgba(0,170,255,.3),0 0 50px rgba(255,255,255,.35)')}}}
.lkw .lc{{display:inline-block}}
.lkdot{{display:inline-block;width:54px;height:54px;border-radius:50%;background:{T['accent']};margin:0 0 14px 18px;box-shadow:0 0 30px {T['accent']}}}
.lkrule{{width:1180px;height:2px;background:rgba(255,255,255,.35);margin-top:46px;transform-origin:left}}
.lkmeta{{width:1180px;display:flex;justify-content:space-between;margin-top:26px;font-size:30px;color:rgba(255,255,255,.88)}}
.lktag{{margin-top:44px;font-size:17px;color:rgba(255,255,255,.4)}}
"""

    def write(self):
        hud = self._hud()
        shutil.copy(GSAP, os.path.join(self.mdir, "gsap.min.js"))
        ticks = "\n".join(self.ticks)
        page = f"""<!doctype html><html><head><meta charset="utf-8"><style>{self.base_css()}{''.join(self.css)}</style></head><body>
<div id="root" data-composition-id="root" data-width="{self.W}" data-height="{self.H}" data-fps="{self.fps}" data-duration="{self.dur}">
<div id="cam">
{chr(10).join(self.els)}
</div>
<div class="vig"></div><div class="grain" id="grain"></div>
{hud}
</div>
<script src="media/gsap.min.js"></script>
<script>
const tl = gsap.timeline({{paused:true}});
function __tick(t){{const b=t/{self.beat};
{ticks}
}}
{(";" + chr(10)).join(self.jsl)};
tl.fromTo("#grain",{{x:0,y:0}},{{x:-40,y:-30,duration:{self.dur},ease:"steps({int(self.dur * 24)})"}},0);
const __clk={{t:0}};
tl.fromTo(__clk,{{t:0}},{{t:{self.dur},duration:{self.dur},ease:"none",onUpdate:()=>__tick(__clk.t)}},0);
tl.set({{}},{{}},{self.dur});
window.__timelines = window.__timelines || {{}};
window.__timelines["root"] = tl;
__tick(0);
</script></body></html>"""
        with open(os.path.join(self.hf, "index.html"), "w") as fh:
            fh.write(page)
        return os.path.join(self.hf, "index.html")

    def preview(self, times_b, out_png, cols=4):
        """Contact sheet of frames at the given beats (Playwright, seeks the timeline)."""
        js = os.path.join(self.out, "_preview.js")
        with open(js, "w") as fh:
            fh.write("""const {chromium}=require('playwright');const path=require('path');
(async()=>{const [page,out,cols,...ts]=process.argv.slice(2);const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
await p.goto('file://'+page);await p.waitForTimeout(800);const shots=[];
for(const t of ts){await p.evaluate((t)=>{window.__timelines.root.seek(+t,false);document.querySelectorAll('[data-start]').forEach(el=>{const s=+el.dataset.start,d=+el.dataset.duration;el.style.visibility=(t>=s&&t<s+d)?'':'hidden';});},t);
await p.waitForTimeout(60);shots.push(await p.screenshot({type:'jpeg',quality:70}));}
const tw=480,th=270,c=+cols;const tp=await b.newPage({viewport:{width:tw*c,height:(th+22)*Math.ceil(shots.length/c)}});
await tp.setContent('<body style="margin:0;background:#222;font-size:0">'+shots.map((s,k)=>`<div style="display:inline-block;width:${tw}px;height:${th+22}px"><img src="data:image/jpeg;base64,${s.toString('base64')}" style="width:${tw}px;height:${th}px"><div style="font:14px monospace;color:#fff">${(+ts[k]).toFixed(2)}s</div></div>`).join('')+'</body>');
await tp.screenshot({path:out,fullPage:true});await b.close();})();""")
        subprocess.run(["node", js, os.path.join(self.hf, "index.html"), out_png, str(cols)] + [str(self.s(b)) for b in times_b], check=True)

    def render(self, out_mp4, workers=4):
        log = out_mp4 + ".log"
        with open(log, "w") as fh:
            subprocess.run(["npx", "--prefix", HF_PREFIX, "hyperframes", "render", "-o", os.path.abspath(out_mp4), "-q", "delivery",
                            "-w", str(workers)], cwd=self.hf, stdout=fh, stderr=subprocess.STDOUT, check=True)
        return out_mp4

    # ------------------------------------------------------------------ sound
    def audio(self, out_wav, chords, intro_beats=4, drop_beat=None, seed=5):
        """Original track on the same grid: kick/hats/bass/stabs after the intro, all out at drop_beat, plus the cues."""
        A = Synth(seed)
        n = int(A.SR * (self.dur + 0.5))
        drums, bass, keys, fx = (np.zeros(n) for _ in range(4))
        drop = self.beats if drop_beat is None else drop_beat
        for k in range(int(self.beats)):
            t = self.s(k)
            bar = k // 4
            root, notes = chords[bar % len(chords)]
            if intro_beats <= k < drop:
                A.add(drums, A.kick(), t, 1.0)
                A.add(drums, A.hat(), t + self.beat / 2, 0.35)
                A.add(drums, A.hat(), t + self.beat * 0.75, 0.12)
                if k % 2 == 1:
                    A.add(drums, A.clap(), t, 0.5)
                for e in (0, 0.5):
                    A.add(bass, A.bass(root, self.beat * 0.42), t + self.beat * e, 0.55)
                if k % 4 == 0:
                    A.add(keys, A.stab(notes, self.beat * 0.9), t, 0.32)
                if k % 4 == 2:
                    A.add(keys, A.stab([m + 12 for m in notes], self.beat * 0.4), t + self.beat / 2, 0.16)
            elif k < intro_beats:
                A.add(keys, A.pad(notes, self.beat * 1.05), t, 0.18)
        for t, kind, g in self.cues:
            snd = A.sfx(kind)
            if snd is not None:
                A.add(fx, snd, t, g)
        dk = np.ones(n)  # sidechain pump from the kick
        for k in range(intro_beats, int(min(drop, self.beats))):
            i0 = int(self.s(k) * A.SR)
            L = int(self.beat * A.SR * 0.6)
            dk[i0:i0 + L] = np.minimum(dk[i0:i0 + L], 0.45 + 0.55 * np.linspace(0, 1, L) ** 0.7)
        mix = drums * 0.8 + bass * dk * 0.75 + A.reverb(keys, 1.2, 0.25) * dk * 0.8 + A.reverb(fx, 0.9, 0.15) * 0.85
        mix = A.hp(mix, 28)[: int(A.SR * self.dur)]
        tt = np.arange(len(mix)) / A.SR
        mix *= np.clip((self.dur - tt) / 0.35, 0, 1)
        mix = np.tanh(mix / (np.abs(mix).max() + 1e-9) * 1.3) * 0.95
        import wave
        with wave.open(out_wav, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(A.SR)
            w.writeframes((np.stack([mix, mix], 1) * 32767).clip(-32767, 32767).astype(np.int16).tobytes())
        return out_wav

    def mux(self, video, wav, out_mp4, crf=18):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", str(crf),
                        "-preset", "slow", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-14:TP=-1:LRA=9", "-ar", "48000", "-c:a", "aac", "-b:a", "256k",
                        "-shortest", "-movflags", "+faststart", out_mp4], check=True)
        return out_mp4


class Synth:
    SR = 44100

    def __init__(self, seed=5):
        self.rng = np.random.default_rng(seed)

    def _t(self, d):
        return np.arange(int(self.SR * d)) / self.SR

    def lp(self, x, f):
        return sosfilt(butter(2, f, "low", fs=self.SR, output="sos"), x)

    def hp(self, x, f):
        return sosfilt(butter(2, f, "high", fs=self.SR, output="sos"), x)

    @staticmethod
    def hz(m):
        return 440.0 * 2 ** ((m - 69) / 12)

    def add(self, buf, sig, t0, g=1.0):
        i = int(t0 * self.SR)
        if i < 0 or i >= len(buf):
            return
        sig = sig[: len(buf) - i]
        buf[i:i + len(sig)] += sig * g

    def reverb(self, x, secs=1.0, wet=0.2):
        t = self._t(secs)
        ir = self.lp(self.rng.standard_normal(len(t)) * np.exp(-t * 6), 6000)
        tail = fftconvolve(x, ir)[: len(x)]
        return x + wet * tail / (np.abs(tail).max() + 1e-9) * (np.abs(x).max() + 1e-9)

    def saw(self, f, t):
        return 2 * ((f * t + self.rng.random()) % 1.0) - 1

    def kick(self):
        t = self._t(0.4)
        f = 48 + 130 * np.exp(-t * 40)
        x = np.sin(2 * np.pi * np.cumsum(f) / self.SR) * np.exp(-t * 7)
        return np.tanh(2.2 * x) + self.hp(self.rng.standard_normal(len(t)), 3000) * np.exp(-t * 350) * 0.3

    def hat(self):
        t = self._t(0.06)
        return self.hp(self.rng.standard_normal(len(t)), 7000) * np.exp(-t * 70) * 0.6

    def clap(self):
        t = self._t(0.22)
        e = sum(np.exp(-np.clip(t - d, 0, None) * 60) * (t >= d) for d in (0, 0.012, 0.024))
        return self.lp(self.hp(self.rng.standard_normal(len(t)), 900), 6000) * e * 0.5

    def bass(self, m, d):
        t = self._t(d)
        x = self.saw(self.hz(m), t) + 0.6 * np.sin(2 * np.pi * self.hz(m) * t)
        return self.lp(x, 700) * np.minimum(1, t / 0.004) * np.exp(-t * 5) * 0.8

    def stab(self, notes, d):
        t = self._t(d)
        x = sum(self.saw(self.hz(m) * (1 + det), t) for m in notes for det in (-0.004, 0.004)) / (2 * len(notes))
        return self.lp(x, 3200) * np.minimum(1, t / 0.005) * np.exp(-t * 6)

    def pad(self, notes, d):
        t = self._t(d)
        x = sum(self.saw(self.hz(m) * (1 + det), t) for m in notes for det in (-0.006, 0, 0.006)) / (3 * len(notes))
        return self.lp(x, 1200) * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.2)

    def sfx(self, kind):
        R, t_ = self.rng, self._t
        if kind == "boop":
            t = t_(0.25)
            f = 180 * np.exp(-t * 12) + 70
            return np.sin(2 * np.pi * np.cumsum(f) / self.SR) * np.exp(-t * 14)
        if kind in ("whoosh", "sweep"):
            d = 0.55 if kind == "whoosh" else 0.9
            t = t_(d)
            env = np.sin(np.pi * t / d) ** 2
            x = self.rng.standard_normal(len(t))
            x = self.lp(x, 2500) * 0.6 + self.hp(x, 4000) * 0.4
            return x * env * 0.7
        if kind == "riser_short":
            t = t_(0.5)
            x = self.hp(R.standard_normal(len(t)), 1500) * (t / 0.5) ** 2 + np.sin(2 * np.pi * np.cumsum(300 + 2400 * (t / 0.5) ** 2) / self.SR) * 0.3 * (t / 0.5)
            return x * 0.8
        if kind in ("hit", "impact"):
            d = 0.6 if kind == "hit" else 1.8
            t = t_(d)
            body = np.sin(2 * np.pi * np.cumsum(40 + 90 * np.exp(-t * 25)) / self.SR) * np.exp(-t * (6 if kind == "hit" else 2.2))
            crack = self.lp(R.standard_normal(len(t)), 5000) * np.exp(-t * 30)
            return np.tanh(2 * body) * 0.9 + crack * 0.5
        if kind == "burst":
            t = t_(0.8)
            return self.lp(R.standard_normal(len(t)), 3000) * np.exp(-t * 6) * 0.8
        if kind in ("glitch", "static"):
            d = 0.45 if kind == "glitch" else 0.3
            t = t_(d)
            x = R.standard_normal(len(t))
            step = 64
            x = np.repeat(x[::step], step)[: len(t)]
            gate = (np.floor(t * 40) % 2 == 0).astype(float) if kind == "glitch" else 1.0
            return self.hp(x, 300) * gate * 0.55
        if kind == "click":
            t = t_(0.05)
            return self.hp(R.standard_normal(len(t)), 2000) * np.exp(-t * 200) * 0.9
        if kind == "bell":
            t = t_(1.2)
            return sum(np.sin(2 * np.pi * f * t) * a for f, a in ((1568, 0.6), (2350, 0.3), (3136, 0.15))) * np.exp(-t * 3.5) * 0.5
        if kind == "tick":
            t = t_(0.03)
            return np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 180) * 0.5
        return None
