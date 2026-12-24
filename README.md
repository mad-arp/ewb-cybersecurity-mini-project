# EWB Cybersecurity Mini Project — Security Assessment (Metasploitable 2)

Junior Security Analyst assessment of a deliberately vulnerable Metasploitable 2 VM in an isolated lab:
passive reconnaissance → host discovery/scanning → vulnerability analysis → risk-rated report.

**Attacker system:** Debian 13 host, native tools (Kali-equivalent; Kali is Debian-based) — `nmap, whois, dig,
nslookup, whatweb, nikto, searchsploit` (Exploit-DB clone), `showmount`.
**Target:** Metasploitable 2 only, QEMU/KVM VM on isolated libvirt network `192.168.100.0/24` (no internet/LAN
forwarding; never bridged). No exploitation beyond the PDF's harmless `id` backdoor check; no password brute scripts.

## Contents
- `Report.pdf` — 5–8 page security assessment report (9 sections, ≥5 findings with CVE/CVSS + fixes)
- `S1.png` … `S6.png` — terminal screenshots (command + real output)
- `*.txt` — raw evidence: whois/DNS/CT recon, discovery, quick/all-port/version/script scans,
  FTP/Samba checks, whatweb/nikto, challenge services (Telnet/1524/NFS)
- `run_scans.sh` — reproducible scan script · `build_report.py` — report generator

## Reproduce
```bash
export TARGET=192.168.100.157   # your Metasploitable 2 IP on the isolated network
./run_scans.sh
python3 build_report.py
```

Student: Maddiveni Akhil Ram Prasad · AI-Powered Cybersecurity Internship - Batch 4
Trainer: Bhanu Prakash · EWB Courses · Deadline: 31 December 2026, 11:59 PM
