# Viva / Interview Notes — EWB Cybersecurity Mini Project

## The 6 trainer viva questions (p.16) — model answers

1. **Passive vs active reconnaissance?**
   Passive = public records only, no packets to target (whois, DNS, certificates, search engines) — target sees nothing.
   Active = direct interaction (nmap scans) — reveals live ports/versions but is detectable and needs authorisation.

2. **Vulnerability vs threat vs risk?**
   Vulnerability = weakness (old vsftpd 2.3.4). Threat = actor/event that can exploit it (remote attacker).
   Risk = likelihood × impact of the threat exploiting the vulnerability (here: unauthenticated, internet-style
   remote code execution as root = Critical risk).

3. **Why did the all-port scan show more ports than the quick scan?**
   Quick scan = top 1000 most common ports. `-p-` scans all 65,535 TCP ports, so it also finds 1524, 2049, 5900,
   6667, etc. Lesson: never trust a top-1000 scan alone.

4. **What does `-sV` do and why does it matter?**
   `-sV` probes each open port and matches banners/responses to service+version (e.g. `vsftpd 2.3.4`,
   `Apache 2.2.8`). Version is what lets you look up CVEs — an open port alone is not a vulnerability.

5. **What is a false negative? Example from this project?**
   A test reporting "safe" when a flaw exists. `smb-vuln*` scripts reported nothing for Samba 3.0.20, but manual
   research + searchsploit showed CVE-2007-2447 affects 3.0.0–3.0.25rc3. No alert ≠ safe; always verify versions.

6. **Which finding first, and why?**
   vsftpd backdoor (CVE-2011-2523, 9.8 Critical): needs no credentials, no user interaction, gives a root shell
   on port 6200. Highest CVSS + easiest to exploit + total impact = fix/disable FTP immediately.

## Likely extra interview questions

- **CIA triad:** Confidentiality (secrets stay secret), Integrity (data unchanged), Availability (service stays up).
  Example: telnet breaks Confidentiality (cleartext passwords); Apache DoS CVE breaks Availability.
- **What is a CVE / CVSS?** CVE = public ID for one known flaw. CVSS = 0.0–10.0 severity score
  (9–10 Critical, 7–8.9 High, 4–6.9 Medium, 0.1–3.9 Low). Always state the CVSS version (v2 vs v3.1).
- **Host-only vs Bridged vs NAT?** Host-only = VM talks only to host (our isolated 192.168.100.0/24) — safest for
  vulnerable VMs. Bridged puts the VM on the real LAN/Wi-Fi — others can attack it — never for Metasploitable.
  NAT in VirtualBox can't be reached from the host, which is why the PDF forbids it there.
- **SYN scan (`-sS`)?** Sends SYN, records SYN-ACK = open, then sends RST (half-open) — faster/less complete handshake.
- **Difference between nmap scripts `-sC` vs `--script`?** `-sC` runs the default safe script set;
  `--script ftp-vsftpd-backdoor` runs one targeted check.
- **What would you fix after the Criticals?** Upgrade Apache 2.2.8/PHP 5.2.4 (EOL), disable Telnet (use SSH),
  kill unknown 1524 service, tighten NFS exports, remove anonymous FTP, patch MySQL — then rescan to verify.
- **Why is anonymous FTP bad even without the backdoor?** Anyone can read/write files without credentials;
  leaks data and can be abused for storage of malicious files.
- **Is an open port a vulnerability?** No. Open + vulnerable version/config + reachable attacker path = vulnerability.
  Always evidence + CVE + fix.
- **Legal/ethics?** Scan only systems you own or have written permission for. In India, unauthorised scanning/testing
  can be an offence under the IT Act 2000 (§43, §66). This lab was isolated and never exposed.

## 30-second project pitch (video call)

"I'm a junior security analyst assessing Metasploitable 2 in an isolated KVM lab. I did passive recon on
nmap.org, then host discovery, a full port scan and version detection with nmap, confirmed the vsftpd 2.3.4
backdoor (CVE-2011-2523, CVSS 9.8) with the ftp-vsftpd-backdoor script, found the Samba false-negative
(CVE-2007-2447) by manual version research, analysed Apache with whatweb and nikto, and investigated Telnet,
port 1524 and NFS as challenge services. My report rates five-plus findings and prioritises the FTP backdoor
for immediate removal."
