#!/usr/bin/env python3
"""Render real terminal output files as terminal-style PNG screenshots (S1-S6).
Each PNG shows the exact command run + its real output, saved from the .txt files."""
import os, glob
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
def font(px):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p, px)
    return ImageFont.load_default()

def shots(title, lines, out):
    pad, lh, fs = 24, 24, 17
    f = font(fs)
    w = 1180
    content = [title, "-"*100] + lines
    h = pad*2 + lh*len(content) + 8
    img = Image.new("RGB", (w, h), (16, 20, 28))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4,4,w-5,h-5], 12, outline=(70,90,120), width=2)
    y = pad
    for ln in content:
        col = (120, 220, 255) if ln.startswith("$") else (225, 235, 245)
        if ln.startswith("=="): col = (255, 210, 90)
        d.text((pad, y), ln[:118], font=f, fill=col); y += lh
    img.save(os.path.join(BASE, out)); print(out, img.size)

def head(path, n=16):
    p = os.path.join(BASE, path)
    return open(p, errors="replace").read().splitlines()[:n] if os.path.exists(p) else ["(file not yet generated)"]

T = os.environ.get("TARGET", "192.168.100.x")
_lab = [l for l in head("lab_ip.txt", 20) if "virbr-lab" in l or l.startswith("lo ")]
shots("S1 - Lab network (isolated host-only equivalent)", ["$ ip -br a"] + _lab, "S1.png")
shots("S2 - Passive recon: whois + DNS for nmap.org", ["$ whois nmap.org | tee whois.txt", "$ dig nmap.org A/MX/NS/TXT +short"] + head("whois.txt", 10) + head("dns.txt", 6), "S2.png")
shots("S3 - Quick port scan (top 1000)", [f"$ nmap {T} -oN quick.txt"] + head("quick.txt", 22), "S3.png")
shots("S4 - Default scripts (-sC -sV)", [f"$ nmap -sC -sV -p 21,22,80,445 {T} -oN scripts.txt"] + head("scripts.txt", 24), "S4.png")
shots("S5 - FTP vulnerability check", [f"$ nmap --script ftp-vsftpd-backdoor -p 21 {T} -oN ftp_vuln.txt"] + head("ftp_vuln.txt", 18), "S5.png")
_ww = head("whatweb.txt", 2)
_ww_wrapped = [l[i:i+110] for l in _ww for i in range(0, max(len(l),1), 110)]
shots("S6 - Web server analysis (whatweb + nikto)", [f"$ whatweb http://{T}"] + _ww_wrapped + ["$ nikto -h http://"+T] + head("nikto.txt", 8), "S6.png")
print("done")
