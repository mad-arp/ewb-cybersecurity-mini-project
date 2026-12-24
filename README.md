# EWB Cybersecurity Mini Project — Security Assessment (Metasploitable 2)

Junior Security Analyst assessment of a deliberately vulnerable Metasploitable 2 VM in an isolated lab:
passive reconnaissance → host discovery/scanning → vulnerability analysis → risk-rated report.

**Attacker system:** Debian 13 host, native tools (Kali-equivalent; Kali is Debian-based) — `nmap, whois, dig,
nslookup, whatweb, nikto, searchsploit` (Exploit-DB clone), `showmount`.

### Why Debian (native) instead of a Kali VM?

The guide suggests a Kali VM inside VirtualBox. Kali Linux is itself built on Debian, and every tool this
project uses (`nmap`, `whois`, `dig`, `whatweb`, `nikto`, …) is a standard Debian package with identical flags
and output. I therefore ran the same tools natively on my Debian 13 host, and ran only the target
(Metasploitable 2) as a VM — under QEMU/KVM instead of VirtualBox — on an **isolated libvirt network**
(`192.168.100.0/24`, bridge `virbr-lab`, no forwarding to the internet or LAN). That is the host-only
equivalent the guide requires: the vulnerable VM is never bridged or NAT-exposed to any real network.
This also keeps the whole assessment reproducible from the host terminal (`run_scans.sh`) on an 8 GB laptop
that would struggle to run two VMs at once. The host is shown below (`fastfetch`, also in
`debian_fastfetch.txt`):

![Debian 13 host — fastfetch](debian_host.png)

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
