"""Hậu xử lý: gắn hiệu ứng (p:timing) và chuyển cảnh Morph theo plan.json.
Chạy: python3 post.py in.pptx plan.json out.pptx"""
import json, math, re, sys, zipfile

src, plan_f, out = sys.argv[1:4]
plan = json.load(open(plan_f, encoding="utf-8"))


class Ids:
    def __init__(self): self.n = 2
    def __call__(self):
        self.n += 1
        return self.n


def tgt(spid): return f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'


def bhvr(I, spid, dur, attr=None, extra=""):
    a = f'<p:attrNameLst><p:attrName>{attr}</p:attrName></p:attrNameLst>' if attr else ""
    return f'<p:cBhvr><p:cTn id="{I()}" dur="{dur}" fill="hold"{extra}/>{tgt(spid)}{a}</p:cBhvr>'


def setvis(I, spid, val="visible", delay=0):
    return (f'<p:set><p:cBhvr><p:cTn id="{I()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="{delay}"/></p:stCondLst></p:cTn>'
            f'{tgt(spid)}<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
            f'<p:to><p:strVal val="{val}"/></p:to></p:set>')


def anim(I, spid, dur, attr, keys, num=False):
    tav = ""
    for tm, v in keys:
        val = f'<p:fltVal val="{v}"/>' if num else f'<p:strVal val="{v}"/>'
        tav += f'<p:tav tm="{tm}"><p:val>{val}</p:val></p:tav>'
    return f'<p:anim calcmode="lin" valueType="num">{bhvr(I, spid, dur, attr)}<p:tavLst>{tav}</p:tavLst></p:anim>'


def filt(I, spid, dur, f, out=False):
    return f'<p:animEffect transition="{"out" if out else "in"}" filter="{f}">{bhvr(I, spid, dur)}</p:animEffect>'


def scale(I, spid, dur, a, b=1.0, mid=None):
    out = ""
    for at in ("ppt_w", "ppt_h"):
        keys = [(0, f"#{at}*{a}")]
        if mid:
            keys += [(int(t * 1000), f"#{at}*{v}") for t, v in mid]
        keys.append((100000, f"#{at}" if b == 1.0 else f"#{at}*{b}"))
        out += anim(I, spid, dur, at, keys)
    return out


def move(I, spid, dur, dx=0.0, dy=0.0, to=False):
    out = ""
    for at, d in (("ppt_x", dx), ("ppt_y", dy)):
        if d:
            off = f"#{at}{'+' if d > 0 else '-'}{abs(d) / 100:.4f}"
            keys = [(0, f"#{at}"), (100000, off)] if to else [(0, off), (100000, f"#{at}")]
            out += anim(I, spid, dur, at, keys)
    return out


def rot(I, spid, dur, a, b):
    return anim(I, spid, dur, "style.rotation", [(0, a), (100000, b)], num=True)


def effect(I, spid, eff, dur):
    """trả (presetClass, presetID, subtype, grpId, behaviors, iterate)"""
    p = eff.split("|")
    n = p[0]
    E = "entr"
    if n == "fade":
        return E, 10, 0, 0, setvis(I, spid) + filt(I, spid, dur, "fade"), ""
    if n == "wipe":
        f, st = {"down": ("wipe(down)", 1), "left": ("wipe(right)", 8), "up": ("wipe(up)", 4)}[p[1]]
        return E, 22, st, 0, setvis(I, spid) + filt(I, spid, dur, f), ""
    if n in ("zoom", "zoomBig"):
        a = 0.85 if n == "zoom" else 0.3
        return E, 53, 16, 0, setvis(I, spid) + filt(I, spid, dur, "fade") + scale(I, spid, dur, a), ""
    if n == "rise":
        return E, 42, 0, 0, setvis(I, spid) + filt(I, spid, dur, "fade") + scale(I, spid, dur, 0.9) + move(I, spid, dur, dy=1.5), ""
    if n == "pop":
        return E, 53, 16, 0, setvis(I, spid) + filt(I, spid, int(dur * 0.5), "fade") + scale(I, spid, dur, 0.01, 1.0, [(55, 1.14), (80, 0.95)]), ""
    if n in ("popLt", "fadeLt"):
        b = setvis(I, spid) + filt(I, spid, dur, "fade")
        if n == "popLt":
            b += scale(I, spid, dur, 0.01, 1.0, [(60, 1.2)])
        return E, 53 if n == "popLt" else 10, 0, 0, b, '<p:iterate type="lt"><p:tmPct val="6000"/></p:iterate>'
    if n == "slide":
        return E, 2, 8 if float(p[1]) > 0 else 2, 0, setvis(I, spid) + filt(I, spid, dur, "fade") + move(I, spid, dur, dx=-float(p[1])), ""
    if n == "roll":
        dx = float(p[1])
        deg = abs(dx) / 100 * 13.333 / math.pi * 360
        return E, 2, 8, 0, setvis(I, spid) + filt(I, spid, int(dur * 0.4), "fade") + move(I, spid, dur, dx=dx) + rot(I, spid, dur, -deg if dx < 0 else deg, 0), ""
    if n == "spinIn":
        d = float(p[1])
        return E, 49, 0, 0, setvis(I, spid) + filt(I, spid, dur, "fade") + scale(I, spid, dur, 0.3) + rot(I, spid, dur, -d, 0), ""
    if n == "sweep":
        d = float(p[1])
        return E, 10, 0, 0, setvis(I, spid) + filt(I, spid, dur, "fade") + rot(I, spid, dur, -d, 0), ""
    if n == "gather":
        dx, dy = float(p[1]), float(p[2])
        return E, 49, 0, 0, setvis(I, spid) + filt(I, spid, dur, "fade") + move(I, spid, dur, dx, dy) + scale(I, spid, dur, 0.4) + rot(I, spid, dur, -180, 0), ""
    if n == "wheel":
        return E, 21, 1, 0, setvis(I, spid) + filt(I, spid, dur, "wheel(1)"), ""
    if n == "circleIn":
        return E, 6, 32, 0, setvis(I, spid) + filt(I, spid, dur, "circle(out)"), ""
    if n == "pulse":
        return "emph", 6, 0, 1, f'<p:animScale>{bhvr(I, spid, dur // 2, extra=" autoRev=\"1\"")}<p:by x="106000" y="106000"/></p:animScale>', ""
    if n in ("spin", "spinLoop"):
        by = 21600000
        extra = ""
        if n == "spinLoop":
            by *= int(p[2])
            extra = f' repeatCount="{int(p[1]) * 1000}"'
        return "emph", 8, 0, 1, f'<p:animRot by="{by}">{bhvr(I, spid, dur, "r", extra)}</p:animRot>', ""
    if n == "flyOut":
        dx, dy = float(p[1]), float(p[2])
        b = (filt(I, spid, dur, "fade", out=True) + move(I, spid, dur, dx, dy, to=True) +
             scale(I, spid, dur, 1.0, 1.5) + rot(I, spid, dur, 0, 160) + setvis(I, spid, "hidden", dur - 1))
        return "exit", 49, 0, 2, b, ""
    if n == "fadeOut":
        return "exit", 10, 0, 2, filt(I, spid, dur, "fade", out=True) + setvis(I, spid, "hidden", dur - 1), ""
    raise ValueError("hiệu ứng lạ: " + eff)


def eff_par(I, spid, eff, dur, delay, node):
    cls, pid, st, grp, b, it = effect(I, spid, eff, dur)
    cid = I()
    # id của cTn phải được cấp trước con; sinh lại theo thứ tự: dùng chỗ giữ chỗ
    return grp, (f'<p:par><p:cTn id="{cid}" presetID="{pid}" presetClass="{cls}" presetSubtype="{st}" fill="hold" grpId="{grp}" nodeType="{node}">'
                 f'<p:stCondLst><p:cond delay="{delay}"/></p:stCondLst>{it}<p:childTnLst>{b}</p:childTnLst></p:cTn></p:par>')


def morph_tr(dur, adv):
    a = f' advTm="{adv}"' if adv else ""
    return ('<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006">'
            '<mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" '
            'xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" Requires="p159">'
            f'<p:transition spd="slow" p14:dur="{dur}"{a}><p159:morph option="byObject"/></p:transition></mc:Choice>'
            f'<mc:Fallback><p:transition spd="slow"{a}><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>')


def build_timing(xml, cfg, sl):
    names = {}
    kinds = {}
    for m in re.finditer(r'<p:(sp|pic)>.*?</p:\1>', xml, re.S):
        c = re.search(r'<p:cNvPr id="(\d+)" name="([^"]*)"', m.group(0))
        if c:
            names[c.group(2)] = c.group(1)
            kinds[c.group(1)] = m.group(1)

    def resolve(unit):
        if unit in names:
            return [names[unit]]
        r = [v for k, v in names.items() if k.startswith(unit + "__")]
        if not r:
            print(f"  ! slide {sl}: không thấy đối tượng '{unit}'")
        return r

    I = Ids()
    outers = []  # mỗi outer: dict(kind, inners[list of str], t)
    blds = set()
    for g in cfg["groups"]:
        auto = g["t"] == "auto"
        if auto and outers:
            o = outers[-1]
            start = o["t"]
        else:
            o = {"auto": auto, "inners": [], "t": 0}
            outers.append(o)
            start = 0
        pars, end, first = [], 0, True
        for unit, eff, dur, delay in g["items"]:
            for spid in resolve(unit):
                node = ("afterEffect" if auto else "clickEffect") if first else "withEffect"
                grp, x = eff_par(I, spid, eff, int(dur), int(delay), node)
                first = False
                pars.append(x)
                if kinds.get(spid) == "sp":
                    blds.add((spid, grp))
                if not eff.startswith("spinLoop"):
                    end = max(end, int(delay) + int(dur))
        o["inners"].append((start, "".join(pars)))
        o["t"] = start + end
    seq = ""
    for i, o in enumerate(outers):
        cond = '<p:cond delay="indefinite"/>'
        if o["auto"] and i == 0:
            cond += '<p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond>'
        inner = "".join(f'<p:par><p:cTn id="{I()}" fill="hold"><p:stCondLst><p:cond delay="{st}"/></p:stCondLst><p:childTnLst>{x}</p:childTnLst></p:cTn></p:par>'
                        for st, x in o["inners"])
        seq += f'<p:par><p:cTn id="{I()}" fill="hold"><p:stCondLst>{cond}</p:stCondLst><p:childTnLst>{inner}</p:childTnLst></p:cTn></p:par>'
    if not seq:
        return ""
    bld = "".join(f'<p:bldP spid="{s}" grpId="{g}" animBg="1"/>' for s, g in sorted(blds, key=lambda t: (int(t[0]), t[1])))
    return ('<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
            '<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>'
            f'{seq}</p:childTnLst></p:cTn>'
            '<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
            '<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>'
            '</p:seq></p:childTnLst></p:cTn></p:par></p:tnLst>'
            f'{"<p:bldLst>" + bld + "</p:bldLst>" if bld else ""}</p:timing>')


def renumber(x):
    # đánh lại id cTn tăng dần theo thứ tự xuất hiện (id 1, 2 giữ nguyên vị trí đầu)
    k = [0]
    def f(m):
        k[0] += 1
        return f'<p:cTn id="{k[0]}"'
    return re.sub(r'<p:cTn id="\d+"', f, x)


zin = zipfile.ZipFile(src)
zout = zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED)
for item in zin.infolist():
    if item.filename.endswith("/"):
        continue
    data = zin.read(item.filename)
    m = re.fullmatch(r"ppt/slides/slide(\d+)\.xml", item.filename)
    if m and m.group(1) in plan:
        sl = m.group(1)
        cfg = plan[sl]
        xml = data.decode("utf-8")
        xml = re.sub(r"<p:transition.*?</p:transition>|<p:transition[^>]*/>", "", xml, flags=re.S)
        if cfg["trans"] == "fadeBlk":
            a = f' advTm="{cfg["adv"]}"' if cfg.get("adv") else ""
            tr = f'<p:transition spd="slow"{a}><p:fade thruBlk="1"/></p:transition>'
        else:
            tr = morph_tr(cfg["dur"], cfg.get("adv"))
        tm = renumber(build_timing(xml, cfg, sl))
        assert "</p:clrMapOvr>" in xml, "thiếu clrMapOvr"
        xml = xml.replace("</p:clrMapOvr>", "</p:clrMapOvr>" + tr + tm, 1)
        data = xml.encode("utf-8")
    zout.writestr(item, data)
zout.close()
print("OK", out)
