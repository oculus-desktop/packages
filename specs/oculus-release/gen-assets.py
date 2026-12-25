#!/usr/bin/env python3
"""Generate the Oculus Desktop brand art (three-arm spiral mark).

Geometry (512 canvas, origin at centre): pupil radius R0=112, rim radius R1=220.
Each arm is bounded by two Archimedean spirals that sweep S degrees from pupil to
rim; three identical arms are rotated 120 degrees. Usage: gen-assets.py [outdir]
"""
import math
import sys
from pathlib import Path

R0, R1, S, N = 112, 220, 150, 30

RAMPS = [("#DCC8FC", "#8B5CF6", "#4F46E5"),   # violet
         ("#7BA3F8", "#3B6FE8", "#2B2FB5"),   # blue
         ("#A99BFA", "#6D5BF0", "#3F37C0")]   # indigo
GRAD = (-203.5, -117.5, 47.5, 82.3)           # gradient vector, arm-local frame
SEAM = "#090D16"


def pt(r, a):
    a = math.radians(a)
    return (r * math.cos(a), r * math.sin(a))


def f(q):
    return "%.1f,%.1f" % q


def curve(p):
    return [pt(R0 + (R1 - R0) * i / N, p + S * i / N) for i in range(N + 1)]


def arm_path():
    c0, c1 = curve(0), curve(120)[::-1]
    return ("M" + f(c0[0]) + " " + " ".join("L" + f(q) for q in c0[1:])
            + " A%d,%d 0 0 1 " % (R1, R1) + f(pt(R1, 120 + S)) + " "
            + " ".join("L" + f(q) for q in c1[1:])
            + " A%d,%d 0 0 0 " % (R0, R0) + f(pt(R0, 0)) + "Z")


def edge_path():
    c0 = curve(0)
    return "M" + f(c0[0]) + " " + " ".join("L" + f(q) for q in c0[1:])


RING = ("M-222,0 a222,222 0 1,0 444,0 a222,222 0 1,0 -444,0 Z "
        "M-112,0 a112,112 0 1,0 224,0 a112,112 0 1,0 -224,0 Z")


def defs_color(prefix=""):
    g = ""
    for k, (a, b, c) in enumerate(RAMPS):
        g += ('<linearGradient id="%sag%d" gradientUnits="userSpaceOnUse" x1="%s" y1="%s" x2="%s" y2="%s">'
              '<stop offset="0" stop-color="%s"/><stop offset="0.5" stop-color="%s"/>'
              '<stop offset="1" stop-color="%s"/></linearGradient>\n' % ((prefix, k) + GRAD + (a, b, c)))
    return (g
            + '<linearGradient id="%srm" gradientUnits="userSpaceOnUse" x1="0" y1="-220" x2="0" y2="220">'
              '<stop offset="0" stop-color="#fff" stop-opacity="0.45"/>'
              '<stop offset="1" stop-color="#fff" stop-opacity="0.05"/></linearGradient>\n' % prefix
            + '<clipPath id="%srg"><path clip-rule="evenodd" d="%s"/></clipPath>\n' % (prefix, RING)
            + '<path id="%sarm" d="%s"/>\n<path id="%sedg" fill="none" d="%s"/>\n'
            % (prefix, arm_path(), prefix, edge_path()))


def mark_color(prefix="", shadow=True):
    """Full-colour mark, centred on the origin, radius 220."""
    p = prefix
    rot = ["", ' transform="rotate(120)"', ' transform="rotate(240)"']
    s = ""
    if shadow:
        s += '<path transform="translate(0,12)" fill-rule="evenodd" fill="#000" opacity="0.3" d="%s"/>\n' % RING
    s += '<g clip-path="url(#%srg)">\n' % p
    for k in range(3):
        s += '<use href="#%sarm" fill="url(#%sag%d)"%s/>\n' % (p, p, k, rot[k])
    s += '<g stroke="%s" stroke-opacity="0.16" stroke-width="14" stroke-linecap="round">' % SEAM
    s += "".join('<use href="#%sedg"%s/>' % (p, r) for r in rot) + "</g>\n"
    s += '<g stroke="%s" stroke-opacity="0.85" stroke-width="4">' % SEAM
    s += "".join('<use href="#%sedg"%s/>' % (p, r) for r in rot) + "</g>\n</g>\n"
    s += '<circle r="219" fill="none" stroke="url(#%srm)" stroke-width="2"/>\n' % p
    return s


def svg(w, h, vb, body, extra=""):
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            'width="%s" height="%s" viewBox="%s"%s>\n%s</svg>\n' % (w, h, vb, extra, body))


def distributor_logo():
    body = "<defs>\n" + defs_color() + "</defs>\n"
    body += '<g transform="translate(64,64) scale(0.2734)">\n' + mark_color() + "</g>\n"
    return svg(128, 128, "0 0 128 128", body)


def symbolic_arm(p0, p1, k, off=8.0, prec=2):
    """Arm between spiral phases p0..p1, baked to 16x16 pixel coordinates (single path data)."""
    def q(r, a):
        x, y = pt(r, a + 120 * k)
        return "%.*f,%.*f" % (prec, x * k16 + off, prec, y * k16 + off)
    k16 = 16.0 / 512 * 1.16
    c0 = [(R0 + (R1 - R0) * i / N, p0 + S * i / N) for i in range(N + 1)]
    c1 = [(R0 + (R1 - R0) * i / N, p1 + S * i / N) for i in range(N + 1)][::-1]
    d = "M" + q(*c0[0]) + "".join("L" + q(*c) for c in c0[1:])
    d += "A%.*f,%.*f 0 0 1 " % (prec, R1 * k16, prec, R1 * k16) + q(*c1[0])
    d += "".join("L" + q(*c) for c in c1[1:])
    d += "A%.*f,%.*f 0 0 0 " % (prec, R0 * k16, prec, R0 * k16) + q(*c0[0]) + "Z"
    return d


def distributor_logo_symbolic():
    # 16x16, one flat path, arms separated by ~1.5px transparent gaps (phase inset on both seams).
    inset = 7.0
    d = "".join(symbolic_arm(inset, 120 - inset, k) for k in range(3))
    return svg(16, 16, "0 0 16 16", '<path fill="#bebebe" d="%s"/>\n' % d)


def wordmark(dark=True):
    fg, sub = ("#F5F5F7", "#9AA0AA") if dark else ("#1E293B", "#94A3B8")
    font = "Inter, 'Nunito Sans', Cantarell, sans-serif"
    body = "<defs>\n" + defs_color() + "</defs>\n"
    if dark:
        body += '<rect width="640" height="720" fill="#1c1d21"/>\n'
    body += '<g transform="translate(320,260) scale(0.8)">\n' + mark_color() + "</g>\n"
    body += ('<text x="320" y="588" text-anchor="middle" font-family="%s" font-size="140" '
             'font-weight="700" letter-spacing="-2.8" fill="%s">oculus</text>\n' % (font, fg))
    body += ('<text x="320" y="668" text-anchor="middle" font-family="%s" font-size="63" '
             'font-weight="300" fill="%s">desktop</text>\n' % (font, sub))
    return svg(640, 720, "0 0 640 720", body)


def wallpaper():
    """3840x2160 dark slate/indigo gradient with a low-contrast iris motif."""
    arms = "".join('<use href="#arm" transform="rotate(%d)"/>' % a for a in (0, 120, 240))
    edges = "".join('<use href="#edg" transform="rotate(%d)"/>' % a for a in (0, 120, 240))
    body = ('<defs>\n'
            '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
            '<stop offset="0" stop-color="#0F172A"/><stop offset="0.55" stop-color="#1E1B4B"/>'
            '<stop offset="1" stop-color="#312E81"/></linearGradient>\n'
            '<radialGradient id="glow" cx="0.72" cy="0.45" r="0.55">'
            '<stop offset="0" stop-color="#4F46E5" stop-opacity="0.35"/>'
            '<stop offset="1" stop-color="#4F46E5" stop-opacity="0"/></radialGradient>\n'
            '<clipPath id="rg"><path clip-rule="evenodd" d="%s"/></clipPath>\n'
            '<path id="arm" d="%s"/>\n<path id="edg" fill="none" d="%s"/>\n</defs>\n'
            '<rect width="3840" height="2160" fill="url(#bg)"/>\n'
            '<rect width="3840" height="2160" fill="url(#glow)"/>\n'
            '<g transform="translate(2760,1000) scale(4.6)" clip-path="url(#rg)">\n'
            '<g fill="#8B5CF6" fill-opacity="0.05">%s</g>\n'
            '<g stroke="#A5B4FC" stroke-opacity="0.09" stroke-width="2.5" fill="none">%s</g>\n</g>\n'
            ) % (RING, arm_path(), edge_path(), arms, edges)
    return svg(3840, 2160, "0 0 3840 2160", body)


def plymouth_logo():
    body = "<defs>\n" + defs_color() + "</defs>\n"
    body += '<g transform="translate(128,128) scale(0.42)">\n' + mark_color(shadow=False) + "</g>\n"
    return svg(256, 256, "0 0 256 256", body)


def plymouth_throbber(i, n):
    """One throbber frame: static mark plus a rotating indigo/violet arc ring."""
    ang = 360.0 * i / n
    r = 118
    a0, a1 = pt(r, ang), pt(r, ang + 100)
    body = "<defs>\n" + defs_color() + (
        '<linearGradient id="ring" gradientUnits="userSpaceOnUse" x1="-120" y1="-120" x2="120" y2="120">'
        '<stop offset="0" stop-color="#4F46E5"/><stop offset="1" stop-color="#8B5CF6"/></linearGradient>\n'
        "</defs>\n")
    body += '<g transform="translate(144,144)">\n'
    body += '<circle r="%d" fill="none" stroke="#4F46E5" stroke-opacity="0.18" stroke-width="5"/>\n' % r
    body += ('<path d="M%s A%d,%d 0 0 1 %s" fill="none" stroke="url(#ring)" stroke-width="5" '
             'stroke-linecap="round"/>\n' % (f(a0), r, r, f(a1)))
    body += '<g transform="scale(0.36)">\n' + mark_color(shadow=False) + "</g>\n</g>\n"
    return svg(288, 288, "0 0 288 288", body)


def plymouth_watermark():
    """The name under the maker's logo and the spinner (the mark itself is in the spinner)."""
    body = ('<text x="120" y="24" text-anchor="middle" font-family="Inter" font-size="20" fill="#8A8F99">'
            '<tspan font-weight="600" fill="#D6D8DD">oculus</tspan> <tspan font-weight="300">desktop</tspan></text>\n')
    return svg(240, 32, "0 0 240 32", body)


def plymouth_prompt():
    """Small password-prompt assets for the two-step plugin (LUKS / disk unlock)."""
    return {
        "bullet.svg": svg(14, 14, "0 0 14 14", '<circle cx="7" cy="7" r="5" fill="#F5F5F7"/>\n'),
        "entry.svg": svg(300, 36, "0 0 300 36",
                         '<rect x="1" y="1" width="298" height="34" rx="6" fill="#000000" '
                         'stroke="#4F46E5" stroke-width="2"/>\n'),
        "box.svg": svg(360, 56, "0 0 360 56",
                       '<rect x="1" y="1" width="358" height="54" rx="10" fill="#000000" '
                       'fill-opacity="0.85" stroke="#312E81" stroke-width="2"/>\n'),
        "lock.svg": svg(32, 32, "0 0 32 32",
                        '<path d="M9,14 V10 a7,7 0 0 1 14,0 V14" fill="none" stroke="#F5F5F7" '
                        'stroke-width="3"/>\n<rect x="5" y="14" width="22" height="15" rx="3" fill="#F5F5F7"/>\n'),
    }


def fastfetch_logo(w=24, h=12):
    """The mark as braille text for fastfetch: $1..$3 select the colour of each arm (see fastfetch.jsonc)."""
    bits = ((1, 8), (2, 16), (4, 32), (64, 128))

    def arm(x, y):
        r = math.hypot(x, y)
        if not R0 <= r <= R1:
            return None
        a = (math.degrees(math.atan2(y, x)) - S * (r - R0) / (R1 - R0)) % 360
        if math.radians(min(a % 120, 120 - a % 120)) * r < 9:  # the seam between two arms
            return None
        return int(a // 120)

    lines = []
    for j in range(h):
        line, colour = "", None
        for i in range(w):
            dots, arms = 0, []
            for sy in range(4):
                for sx in range(2):
                    k = arm(((i + (sx + 0.5) / 2) / w * 2 - 1) * 224, ((j + (sy + 0.5) / 4) / h * 2 - 1) * 224)
                    if k is not None:
                        dots |= bits[sy][sx]
                        arms.append(k)
            if dots:
                k = max(range(3), key=arms.count)
                if k != colour:
                    line, colour = line + "$%d" % (k + 1), k
                line += chr(0x2800 + dots)
            else:
                line += " "
        lines.append(line.rstrip())
    return "\n".join(lines) + "\n"


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    files = {
        "distributor-logo.svg": distributor_logo(),
        "distributor-logo-symbolic.svg": distributor_logo_symbolic(),
        "oculus-wordmark.svg": wordmark(True),
        "oculus-wordmark-light.svg": wordmark(False),
        "oculus-wallpaper.svg": wallpaper(),
        "plymouth-logo.svg": plymouth_logo(),
        "fastfetch-logo.txt": fastfetch_logo(),
    }
    for name, data in files.items():
        (out / name).write_text(data, encoding="utf-8")
    ply = out / "plymouth"
    ply.mkdir(exist_ok=True)
    for name, data in plymouth_prompt().items():
        (ply / name).write_text(data)
    (ply / "watermark.svg").write_text(plymouth_watermark())
    thr = out / "throbber"
    thr.mkdir(exist_ok=True)
    frames = 36
    for i in range(frames):
        (thr / ("throbber-%04d.svg" % (i + 1))).write_text(plymouth_throbber(i, frames))


if __name__ == "__main__":
    main()
