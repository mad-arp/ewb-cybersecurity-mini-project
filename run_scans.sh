#!/usr/bin/env bash
# EWB Cybersecurity Mini Project - reproducible scan script
# Attacker: Debian 13 host (native, Kali-equivalent tools)
# Target: Metasploitable 2 VM ONLY, on isolated libvirt network 192.168.100.0/24
# Usage:  TARGET=192.168.100.x ./run_scans.sh
set -u
cd "$(dirname "$0")"
: "${TARGET:?Set TARGET to the Metasploitable 2 IP, e.g. TARGET=192.168.100.101}"
export TARGET
echo "[*] Target: $TARGET"
echo "[*] Host-only/isolated lab check:"; ip -br a | grep -E 'virbr-lab|192\.168\.100' || true

sudo nmap -sn 192.168.100.0/24 -oN discovery.txt
ping -c 4 "$TARGET" | tee ping.txt
nmap "$TARGET" -oN quick.txt
sudo nmap -sS -p- "$TARGET" -oN allports.txt
sudo nmap -sV -O -p 21,22,23,25,80,139,445,3306 "$TARGET" -oN ver.txt
nmap -sC -sV -p 21,22,80,445 "$TARGET" -oN scripts.txt

nmap --script ftp-anon -p 21 "$TARGET" -oN ftp_anon.txt
nmap --script ftp-vsftpd-backdoor -p 21 "$TARGET" -oN ftp_vuln.txt
nmap --script smb-os-discovery -p 445 "$TARGET" -oN smb_os.txt
sudo nmap --script 'smb-vuln*' -p 139,445 "$TARGET" -oN smb_vuln.txt

whatweb "http://$TARGET" | tee whatweb.txt
nikto -h "http://$TARGET" -maxtime 180s -ask no -o nikto.txt

# Challenge (3 services): Telnet 23, unknown 1524, NFS 2049
sudo nmap -sV -p 1524 "$TARGET" -oN challenge_1524.txt
/usr/sbin/showmount -e "$TARGET" > challenge_nfs.txt 2>&1 || true
# Telnet: service/version + cleartext note (no login attempted)
nmap -sV -p 23 "$TARGET" -oN challenge_telnet.txt

echo "[*] Done. Outputs in $(pwd)"
ls -lh *.txt
