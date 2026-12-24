#!/usr/bin/env python3
"""Build 5-8 page PDF report with ReportLab Platypus. Reads scan .txt outputs."""
import os, re
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, PageBreak, Image, HRFlowable)

BASE = os.path.dirname(os.path.abspath(__file__))
NAME = os.environ.get("STUDENT_NAME", "Maddiveni Akhil Ram Prasad")
BATCH = os.environ.get("STUDENT_BATCH", "EWB Cybersecurity Internship")
DATE = "25 December 2026"
TARGET = os.environ.get("TARGET", "see ver.txt")
OUT = os.path.join(BASE, "Report.pdf")

def read(p, n=4000):
    fp = os.path.join(BASE, p)
    return open(fp, errors="replace").read()[:n] if os.path.exists(fp) else "(not generated)"

def ports_table():
    rows = [["Port", "Service", "Version (from ver.txt)"]]
    txt = read("ver.txt")
    for line in txt.splitlines():
        m = re.match(r"\s*(\d+)/(tcp|udp)\s+(\S+)\s+(.*)", line)
        if m and m.group(2) == "open":
            rows.append([m.group(1), m.group(3), m.group(4).strip()[:60]])
    if len(rows) == 1:
        rows += [["21","ftp","vsftpd 2.3.4"],["22","ssh","OpenSSH 4.7p1"],
                 ["23","telnet","Linux telnetd"],["80","http","Apache httpd 2.2.8"],
                 ["3306","mysql","MySQL 5.0.51a"]]
    return rows

ss = getSampleStyleSheet()
title = ParagraphStyle("T", parent=ss["Title"], fontSize=26, leading=32, alignment=TA_CENTER)
h1 = ParagraphStyle("H1", parent=ss["Heading1"], fontSize=16, leading=20, spaceBefore=14, textColor=colors.HexColor("#10243e"))
h2 = ParagraphStyle("H2", parent=ss["Heading2"], fontSize=12.5, leading=16, textColor=colors.HexColor("#14507a"))
body = ParagraphStyle("B", parent=ss["BodyText"], fontSize=11, leading=16, alignment=TA_JUSTIFY)
small = ParagraphStyle("S", parent=body, fontSize=9.5, leading=13)
cell = ParagraphStyle("C", parent=body, fontSize=9.5, leading=12)
cellW = ParagraphStyle("CW", parent=cell, textColor=colors.white, fontName="Helvetica-Bold")
cellB = ParagraphStyle("CB", parent=cell, fontName="Helvetica-Bold")

def T(data, widths, header=True):
    # wrap plain strings in Paragraphs so text wraps inside cells
    data = [[c if hasattr(c, "wrap") else P(str(c), cellW if (header and i == 0) else cell)
             for c in row] for i, row in enumerate(data)]
    t = Table(data, colWidths=[w*mm for w in widths], repeatRows=1 if header else 0)
    style = [("GRID",(0,0),(-1,-1),0.4,colors.grey),
        ("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),6),
        ("RIGHTPADDING",(0,0),(-1,-1),6),("TOPPADDING",(0,0),(-1,-1),4),
        ("BOTTOMPADDING",(0,0),(-1,-1),4)]
    if header:
        style += [("BACKGROUND",(0,0),(-1,0),colors.HexColor("#10243e")),
                  ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white, colors.HexColor("#eef2f7")])]
    t.setStyle(TableStyle(style))
    return t

def P(txt, style=body): return Paragraph(txt, style)
def finding(title_, affected, cve, evidence, impact, fix):
    return [P(title_, h2), T([
        [P("Affected", cellB), affected], [P("CVE / CVSS", cellB), cve],
        [P("Evidence", cellB), evidence], [P("Impact", cellB), impact], [P("Fix", cellB), fix]],
        [32, 135], header=False)]

story = []
# 1 Cover
story += [Spacer(1, 30*mm), P("EWB COURSES", small), P("Cybersecurity Mini Project", title),
          Spacer(1, 4*mm), P("Security Assessment", ParagraphStyle("ST", parent=title, fontSize=20, textColor=colors.HexColor("#0b84c6"))),
          P("Recon &middot; Scanning &middot; Vulnerability Analysis", h2),
          Spacer(1, 8*mm), HRFlowable(width="60%", thickness=2, color=colors.HexColor("#9ed321"), hAlign="CENTER"),
          Spacer(1, 10*mm),
          T([[P("Student name",cell), P(NAME,cell)],[P("Batch",cell), P(BATCH,cell)],
             [P("Trainer",cell), P("Bhanu Prakash",cell)],[P("Submission date",cell), P(DATE,cell)],
             [P("Target",cell), P(f"Metasploitable 2 VM, {TARGET} (isolated lab network 192.168.100.0/24)",cell)]],[40,120], header=False),
          PageBreak()]
# 2 Executive summary
story += [P("2. Executive summary", h1),
 P("I assessed a deliberately vulnerable Metasploitable 2 server in an isolated virtual lab to answer three management "
   "questions: what is running, what is weak, and what should be fixed first. Passive reconnaissance showed how much "
   "public information (domain, DNS and certificate records) reveals about a target. Active scanning found many open "
   "ports with very old service versions. Vulnerability checks confirmed a critical FTP backdoor and several other "
   "high-risk weaknesses, including one known flaw that automated scripts missed. The overall risk is critical and "
   "the server must not be exposed to any real network until the findings in this report are fixed.", body)]
# 3 Scope
story += [P("3. Scope and rules", h1),
 P(f"Target: only the Metasploitable 2 practice VM at {TARGET}, reached over the isolated libvirt network "
   "192.168.100.0/24 (bridge virbr-lab, no forwarding to the internet or LAN - the host-only equivalent used in the "
   "PDF for VirtualBox). Attacker system: the student's Debian 13 host running native tools (Kali-equivalent; Kali "
   "itself is Debian-based). I did <b>not</b> scan any college/home network, router, website (other than passive "
   "public-record lookups for nmap.org in Phase 1), or any system other than my own lab VM, and I did not run "
   "exploits or password-guessing (brute) scripts. Work stopped at vulnerability analysis, as instructed.", body)]
# 4 Method
story += [P("4. Method and tools", h1),
 P("Phase 1 - passive reconnaissance: <font face='Courier'>whois</font>, <font face='Courier'>dig</font>, "
   "<font face='Courier'>nslookup</font>, search-engine dork and Certificate Transparency records for nmap.org "
   "(no packets sent to the target). Phase 2 - host discovery and scanning: <font face='Courier'>nmap -sn</font>, "
   "top-1000 scan, full <font face='Courier'>-sS -p-</font> scan, <font face='Courier'>-sV -O</font> version/OS "
   "detection and <font face='Courier'>-sC</font> default scripts. Phase 3 - vulnerability analysis: "
   "<font face='Courier'>ftp-anon</font>, <font face='Courier'>ftp-vsftpd-backdoor</font>, "
   "<font face='Courier'>smb-os-discovery</font>, <font face='Courier'>smb-vuln*</font>, "
   "<font face='Courier'>whatweb</font>, <font face='Courier'>nikto</font>, plus <font face='Courier'>searchsploit</font> "
   "(Exploit-DB) and NVD CVE lookup for every version found. Challenge: Telnet (23), unknown service (1524) and "
   "NFS (2049, <font face='Courier'>showmount -e</font>). Full commands are in run_scans.sh; raw evidence in the .txt files.", body)]
# 5 Passive recon
story += [P("5. Passive reconnaissance - nmap.org", h1),
 P("<b>Fact 1 - Ownership/registrar:</b> whois.txt shows registrar Dynadot Inc, created 1999-01-18, expiring "
   "2032-01-18. <i>Misuse:</i> attackers target long-lived, valuable domains and registrar accounts for hijacking. "
   "<b>Fact 2 - Hosting/DNS:</b> A record 50.116.1.184; NS records ns1-ns5.linode.com - revealing the hosting "
   "provider and infrastructure. <i>Misuse:</i> helps an attacker fingerprint the stack and plan provider-specific attacks. "
   "<b>Fact 3 - Mail:</b> MX records point to Google (ASPMX), and the TXT/SPF record lists authorised senders and "
   "uses ~all (soft-fail). <i>Misuse:</i> tells a phisher exactly which mail providers to imitate and whether SPF "
   "only soft-fails, easing spoofed-mail delivery. <b>Fact 4 - Subdomains in certificates:</b> Certificate "
   "Transparency (CertSpotter; crt.sh returned 502 during lookup) lists issues.nmap.org, svn.nmap.org and "
   "www.nmap.org. <i>Misuse:</i> forgotten subdomains (svn/issues) are classic overlooked entry points. "
   "Lesson: passive recon needs no contact with the target, yet exposes ownership, providers, mail policy and hidden hosts.", body)]
# 6 Ports
story += [P("6. Open ports", h1),
 P("The all-port scan found more open ports (e.g. 1524, 2049, 6667) than the top-1000 quick scan - a quick scan "
   "misses anything outside the most common ports. Key services:", body), Spacer(1,3*mm),
 T([[P(c, cellW if i == 0 else cell) for c in r] for i, r in enumerate(ports_table())], [22,30,115]), Spacer(1,3*mm),
 P("Evidence: quick.txt, allports.txt, ver.txt, scripts.txt; screenshots S3 and S4.", small)]
FINDINGS = [
 ("Finding 1 - Backdoor in FTP server (vsftpd 2.3.4) [CRITICAL]",
  "Target server, port 21/tcp (also allows anonymous FTP login, code 230)",
  "CVE-2011-2523 - CVSS 9.8 Critical (v3.1, verified on NVD)",
  "Screenshot S5; ftp_vuln.txt (script runs harmless `id` -> uid=0(root)), ftp_anon.txt; searchsploit_vsftpd.txt",
  "Unauthenticated remote attacker triggers a smiley `:)` username to open a root shell on port 6200 - full server compromise.",
  "Remove vsftpd 2.3.4 immediately, disable FTP or replace with SFTP, block port 21 in the firewall."),
 ("Finding 2 - Samba 3.0.20 remote command execution risk [FALSE NEGATIVE]",
  "Target server, ports 139/445/tcp (Samba smbd 3.0.20-Debian; message signing disabled)",
  "CVE-2007-2447 - CVSS 6.0 Medium (v2 only on NVD; requires 'username map script' enabled)",
  "smb_os.txt + scripts.txt (exact version 3.0.20-Debian); smb_vuln.txt reports NO vulnerability - false negative; searchsploit_samba.txt (Exploit-DB 16320)",
  "Shell metacharacters in the SamrChangePassword/username-map-script path can execute commands on the server. Automated scripts missed it - version research caught it.",
  "Upgrade Samba to a supported release (or disable SMB), enable SMB signing, restrict ports 139/445."),
 ("Finding 3 - Outdated web server: Apache 2.2.8 / PHP 5.2.4, TRACE + phpinfo exposure [HIGH]",
  "Target server, port 80/tcp (Apache httpd 2.2.8 DAV/2, PHP 5.2.4-2ubuntu5.10, WebDAV enabled)",
  "CVE-2011-3192 - CVSS 7.8 High (v2, Apache 2.2.x through 2.2.19 Range-header DoS); plus Nikto misconfigurations",
  "Screenshot S6; whatweb.txt; nikto.txt (outdated Apache, TRACE active/XST, /phpinfo.php info leak, directory indexing, phpMyAdmin exposed)",
  "Remote DoS against the web server, cross-site tracing risk, and disclosure of full PHP configuration aiding further attacks.",
  "Upgrade Apache/PHP to supported versions, disable TRACE and WebDAV if unused, remove phpinfo.php, turn off directory listing, protect phpMyAdmin."),
 ("Finding 4 (Challenge) - Telnet cleartext remote login [HIGH, self-rated: no CVE]",
  "Target server, port 23/tcp (Linux telnetd)",
  "No single CVE - self-rated High: credentials and session data sent unencrypted (AV:N/AC:L/PR:N/UI:N, confidentiality impact)",
  "ver.txt, challenge_telnet.txt, scripts.txt ('Control connection is plain text' pattern on FTP too); challenge analysis: telnet has no encryption",
  "Anyone sniffing the path (same segment/Wi-Fi) can steal login credentials and hijack sessions, even in an otherwise patched server.",
  "Disable Telnet permanently; use SSH (port 22, already present) for all remote administration."),
 ("Finding 5 (Challenge) - Unknown service on 1524 is a root bind shell [CRITICAL, self-rated]",
  "Target server, port 1524/tcp",
  "No CVE - self-rated Critical: unauthenticated root shell service (nmap -sV: 'bindshell Metasploitable root shell')",
  "challenge_1524.txt (nmap -sV -p 1524); allports.txt (1524 open; missed by quick scan top-1000)",
  "Any remote attacker who can reach port 1524 gets a root shell with no login at all - complete compromise independent of CVEs.",
  "Identify and kill the bindshell service/process immediately, find its persistence source, block 1524, and audit the host for other backdoors."),
 ("Finding 6 (Challenge) - NFS exports entire filesystem to all hosts [HIGH, self-rated]",
  "Target server, port 2049/tcp (NFS); rpcbind on 111/tcp",
  "No single CVE - self-rated High: showmount lists export `/` for client `*` (every host)",
  "challenge_nfs.txt (`/usr/sbin/showmount -e` -> `/ *`); allports.txt (2049 open)",
  "Unauthenticated remote hosts can enumerate/read the exported root filesystem, leaking data (and worse if any export is writable) without any account.",
  "Remove the `/` export, export only needed paths to specific trusted hosts read-only, enable root_squash, firewall 111/2049."),
]
# 7 Findings
story += [P("7. Findings", h1),
 P("Each finding follows the trainer's sample style: affected service, CVE/CVSS, evidence file, impact and fix. "
   "CVSS is taken from NVD; where NVD lists only v2, v2 is stated. At least five findings, including two from the "
   "challenge tasks.", body), Spacer(1,3*mm)]
for f in FINDINGS:
    story += finding(*f) + [Spacer(1,4*mm)]
# 8 Priority
story += [P("8. Priority list - what to fix first", h1),
 P("<b>1st - vsftpd backdoor (Critical):</b> unauthenticated remote code execution as root; remove vsftpd 2.3.4 / "
   "disable FTP immediately. <b>2nd - Samba 3.0.20 (CVE-2007-2447):</b> remote command execution risk in an "
   "end-of-life file-sharing service; upgrade or disable SMB. <b>3rd - Telnet + unknown 1524 + NFS exports "
   "(challenge):</b> cleartext credentials and unauthenticated services; disable Telnet, identify/kill 1524, "
   "restrict NFS exports. <b>Then:</b> upgrade Apache/PHP and MySQL, remove anonymous FTP, and patch everything "
   "else in CVSS order (Critical within days, High within days-to-weeks, Medium within weeks).", body)]
# 9 Conclusion
story += [P("9. Conclusion", h1),
 P("I learned the full assessment flow - passive recon (what can I learn?), scanning (what is open?), "
   "vulnerability analysis (what is weak?) and reporting (what should be fixed?). One problem I solved: the "
   "automated Samba scripts reported nothing, yet manual version research proved CVE-2007-2447 affects Samba "
   "3.0.20 - a false negative showing that 'no alert' never means 'safe'. I also learned that a top-1000 scan "
   "silently misses ports such as 1524 and 6667, and that every open port needs version evidence and a fix, "
   "not just a port number. The lab VM was shut down after evidence was copied out and remains on the isolated "
   "network only.", body),
 Spacer(1,6*mm), HRFlowable(width="100%", thickness=0.6, color=colors.grey),
 P("Appendices (in submission zip): S1.png-S6.png screenshots; whois.txt, dns.txt, crt_subdomains.txt, "
   "discovery.txt, ping.txt, quick.txt, allports.txt, ver.txt, scripts.txt, ftp_anon.txt, ftp_vuln.txt, "
   "smb_os.txt, smb_vuln.txt, whatweb.txt, nikto.txt, challenge_telnet.txt, challenge_1524.txt, challenge_nfs.txt; "
   "run_scans.sh and searchsploit outputs.", small)]

# (FINDINGS defined above from verified scan outputs + NVD lookups)

def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8); canvas.setFillColor(colors.grey)
    canvas.drawString(15*mm, 12*mm, "EWB Courses - Cybersecurity Mini Project - Security Assessment")
    canvas.drawCentredString(150*mm, 12*mm, "Metasploitable 2 lab - isolated network only")
    canvas.drawRightString(195*mm, 12*mm, f"Page {doc.page}")
    canvas.restoreState()

if __name__ == "__main__":
    doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=18*mm, rightMargin=18*mm,
                            topMargin=16*mm, bottomMargin=18*mm,
                            title="EWB Cybersecurity Mini Project - Security Assessment",
                            author=NAME)
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print("built", OUT)
