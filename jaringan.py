import hashlib
import os, socket, re, ssl, urllib.request, urllib.error
from urllib.parse import urlparse
import datetime, base64, random, string, ipaddress, json, time

def pause():
    input("\nTekan Enter buat balik ke menu...")

def cek_ip():
    domain = input("Domain (contoh: google.com): ").strip().lower()
    domain = domain.replace("https://", "").replace("http://", "")
    domain = domain.split("/")[0].strip()
    if not domain or " " in domain:
        print("[-] Domain kosong / salah ketik, contoh: google.com")
        return
    print("[*] Cek IP:", domain)
    try:
        ip = socket.gethostbyname(domain)
        print(f"[+] IP {domain} = {ip}")
        print("[+] Domain ditemukan & aktif")
    except socket.gaierror:
        print(f"[-] Domain {domain} tidak ditemukan")
        print("[-] Cek lagi ejaannya, mungkin typo / tidak terdaftar")
    except Exception as e:
        print("[-] Gagal:", e)

def scan_port():
    host = input("IP / Domain target (punya sendiri / izin): ").strip().lower()
    host = host.replace("https://", "").replace("http://", "").split("/")[0]
    if not host or " " in host:
        print("[-] Target kosong / salah ketik")
        return
    try:
        ip = socket.gethostbyname(host)
    except Exception:
        print(f"[-] Host {host} tidak ditemukan")
        return
    print(f"[*] Scanning {host} ({ip})...")

    def terbuka(port):
        s = socket.socket(); s.settimeout(2)
        hasil = s.connect_ex((ip, port)) == 0
        s.close()
        return hasil

    # port kontrol, harusnya tutup
    if host not in ("127.0.0.1", "localhost") and terbuka(12345):
        print("[!] PERINGATAN: Port kontrol 12345 ikut terbuka!")
        print("[!] Jaringan kamu kemungkinan intercept semua port")
        print("[!] Hasil scan di bawah TIDAK bisa dipercaya 100%")

    layanan = {21:"FTP",22:"SSH",23:"Telnet",25:"SMTP",53:"DNS",
               80:"HTTP",110:"POP3",143:"IMAP",443:"HTTPS",
               3306:"MySQL",8080:"HTTP-Alt"}
    ada = False
    for port, nama in layanan.items():
        if terbuka(port):
            print(f"[+] Port {port} ({nama}) TERBUKA")
            ada = True
    if not ada:
        print("[-] Tidak ada port umum yang terbuka")
    print("Scan selesai.")

def ping_domain():
    import subprocess
    domain = input("Domain (contoh: google.com): ").strip().lower()
    domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
    if not re.fullmatch(r"[a-z0-9.-]+", domain) or ".." in domain:
        print("[-] Domain tidak valid!")
        print("[-] Cuma boleh huruf, angka, titik dan strip")
        print("[-] Contoh benar: google.com")
        return
    print(f"[*] Ping {domain}...")
    try:
        subprocess.run(["ping", "-c", "4", domain], timeout=15)
    except Exception as e:
        print("[-] Gagal ping:", e)

def cek_lokasi_ip():
    import urllib.request, json
    ip = input("IP / domain (kosongkan = IP papai): ").strip()
    try:
        url = f"http://ip-api.com/json/{ip}"
        with urllib.request.urlopen(url, timeout=5) as r:
            data = json.loads(r.read())
        if data.get("status") != "success":
            print("Gagal:", data.get("message"))
            return
        print("IP       :", data.get("query"))
        print("Negara   :", data.get("country"))
        print("Provinsi :", data.get("regionName"))
        print("Kota     :", data.get("city"))
        print("Provider :", data.get("isp"))
    except Exception as e:
        print("Gagal cek lokasi IP:", e)

def cek_ip_publik():
    import urllib.request, json
    try:
        data = json.loads(urllib.request.urlopen("http://ip-api.com/json/", timeout=10).read())
        print("IP Publik:", data.get("query"))
        print("Kota:", data.get("city"), "| Negara:", data.get("country"))
        print("Provider:", data.get("isp"))
    except Exception as e:
        print("Gagal:", e)
    input("Tekan Enter buat balik ke menu...")

def dns_lookup():
    import socket
    domain = input("Domain (contoh: google.com): ").strip()
    try:
        print("IP:", socket.gethostbyname(domain))
        print("Info:", socket.gethostbyname_ex(domain))
    except Exception as e:
        print("Gagal:", e)
    input("Tekan Enter buat balik ke menu...")

def traceroute_domain():
    import subprocess, shutil
    domain = input("Domain (contoh: google.com): ").strip()
    cmd = "traceroute" if shutil.which("traceroute") else "traceroute"
    try:
        subprocess.run([cmd, "-m", "15", domain], timeout=60)
    except Exception as e:
        print("Gagal, mungkin perlu: pkg install traceroute")
        print(e)
    input("Tekan Enter buat balik ke menu...")

def kalkulator_subnet():
    import ipaddress
    teks=input("IP/CIDR (contoh: 192.168.1.10/24): ").strip()
    try:
        net=ipaddress.ip_network(teks, strict=False)
        print("Network   :", net.network_address)
        print("Broadcast :", net.broadcast_address)
        print("Netmask   :", net.netmask)
        print("Total IP  :", net.num_addresses)
        print("Host bisa dipake:", max(net.num_addresses-2,0))
        print("IP pertama:", net.network_address+1)
        print("IP terakhir:", net.broadcast_address-1)
    except Exception as e:
        print("Format salah papai:", e)

def scan_port_manual():
    import socket
    host=input("Host/IP (contoh: google.com): ").strip()
    try:
        ip=socket.gethostbyname(host)
    except Exception as e:
        print("Host gak ketemu:", e); return
    print("Scan", host, "->", ip)
    ports={21:"FTP",22:"SSH",23:"Telnet",25:"SMTP",53:"DNS",80:"HTTP",110:"POP3",143:"IMAP",443:"HTTPS",3306:"MySQL",3389:"RDP",8080:"HTTP-Alt"}
    for port,nama in ports.items():
        sock=socket.socket()
        sock.settimeout(1)
        hasil=sock.connect_ex((ip,port))
        print(port, nama, "->", "TERBUKA" if hasil==0 else "tertutup")
        sock.close()

def cek_jenis_ip():
    import ipaddress
    teks=input("IP (contoh: 192.168.1.1): ").strip()
    try:
        ip=ipaddress.ip_address(teks)
    except Exception as e:
        print("IP gak valid:", e); return
    if ip.is_loopback: jenis="Loopback (diri sendiri)"
    elif ip.is_multicast: jenis="Multicast (siaran grup)"
    elif ip.is_private: jenis="Private (jaringan lokal/rumah)"
    elif ip.is_reserved: jenis="Reserved (cadangan khusus)"
    else: jenis="Publik (internet)"
    print("IP:", ip)
    print("Jenis:", jenis)
    print("Versi: IPv", ip.version, sep="")

def reverse_dns():
    ip = input("IP (contoh: 8.8.8.8): ").strip()
    try:
        nama, alias, daftar_ip = socket.gethostbyaddr(ip)
        print("IP:", ip)
        print("Nama domain:", nama)
        print("Alias:", alias if alias else "-")
    except Exception as e:
        print("Gagal / tidak ada nama domain:", e)

def cek_lokasi_api():
    ip = input("IP (contoh: 8.8.8.8, kosongin buat IP sendiri): ").strip()
    url = "http://ip-api.com/json/" + ip
    try:
        data = json.loads(urllib.request.urlopen(url, timeout=5).read())
        print("IP:", data.get("query"))
        print("Negara:", data.get("country"))
        print("Kota:", data.get("city"))
        print("Provider:", data.get("isp"))
        print("Zona waktu:", data.get("timezone"))
    except Exception as e:
        print("Gagal ambil API:", e)

def bongkar_link_pendek():
    import urllib.request, urllib.error
    from urllib.parse import urlparse
    print("\n=== BONGKAR LINK PENDEK ===")
    print("Tempel link pendeknya, mamai liatin tujuan aslinya")
    url = input("Link: ").strip()
    if not url:
        print("Linknya kosong papai")
        input("\nTekan Enter buat balik ke menu...")
        return
    if not url.startswith("http"):
        url = "https://" + url
    print(f"\nLink awal : {url}")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            akhir = r.geturl()
            print(f"Tujuan    : {akhir}")
            print(f"Status    : {r.status}")
            domain = urlparse(akhir).netloc
            print(f"Domain    : {domain}")
            if akhir == url:
                print("\nLink ini gak muter-muter, langsung ke tujuan")
            else:
                print("\nHati-hati papai, link ini ngalihin ke tempat lain!")
            kata_bahaya = ["login", "verifikasi", "hadiah", "gratis", "dana", "ovo", "bri", "bca", "password"]
            kena = [k for k in kata_bahaya if k in akhir.lower()]
            if kena:
                print(f"PERINGATAN: ada kata mencurigakan: {', '.join(kena)}")
                print("Jangan isi password / OTP di situ ya papai!")
    except Exception as e:
        print(f"\nGagal dibuka papai: {e}")
        print("Bisa jadi linknya mati atau diblokir")
    input("\nTekan Enter buat balik ke menu...")

def bongkar_link_pendek():
    import urllib.request, urllib.error
    from urllib.parse import urlparse, urljoin
    print("\n=== BONGKAR LINK PENDEK ===")
    url = input("Link: ").strip()
    if not url:
        print("Linknya kosong papai")
        input("\nTekan Enter buat balik ke menu...")
        return
    if not url.startswith("http"):
        url = "https://" + url
    print(f"\nLink awal : {url}")
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None
    opener = urllib.request.build_opener(NoRedirect)
    sekarang = url
    for i in range(10):
        try:
            req = urllib.request.Request(sekarang, headers={"User-Agent": "Mozilla/5.0"}, method="HEAD")
            with opener.open(req, timeout=10) as r:
                print(f"Tujuan    : {sekarang}")
                print(f"Status    : {r.status} (hidup)")
                break
        except urllib.error.HTTPError as e:
            lokasi = e.headers.get("Location")
            if e.code in (301,302,303,307,308) and lokasi:
                sekarang = urljoin(sekarang, lokasi)
                print(f"Dialihkan -> {sekarang}")
                continue
            print(f"Tujuan    : {sekarang}")
            print(f"Status    : {e.code}")
            break
        except Exception as e:
            print(f"Gagal papai: {e}")
            break
    domain = urlparse(sekarang).netloc
    print(f"Domain akhir: {domain}")
    if sekarang != url:
        print("\nHati-hati, link pendek ini ngalihin ke domain di atas!")
    kata = ["login","verifikasi","hadiah","gratis","password","otp"]
    kena = [k for k in kata if k in sekarang.lower()]
    if kena:
        print(f"PERINGATAN kata mencurigakan: {', '.join(kena)}")
    input("\nTekan Enter buat balik ke menu...")

def cek_website_down():
    import urllib.request, urllib.error, time
    print("\n=== CEK WEBSITE DOWN ===")
    url = input("Website (contoh google.com): ").strip()
    if not url:
        print("Kosong papai")
        input("\nTekan Enter buat balik ke menu...")
        return
    if not url.startswith("http"):
        url = "https://" + url
    print(f"\nNgecek {url} ...")
    mulai = time.time()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            detik = time.time() - mulai
            print(f"Status  : HIDUP ({r.status})")
            print(f"Respon  : {detik:.2f} detik")
            if detik < 1:
                print("Cepet banget papai")
            elif detik < 3:
                print("Normal")
            else:
                print("Lambat, bisa websitenya berat atau sinyal papai")
    except urllib.error.HTTPError as e:
        detik = time.time() - mulai
        print(f"Status  : HIDUP tapi error {e.code}")
        print(f"Respon  : {detik:.2f} detik")
        print("Servernya jawab, jadi bukan down total")
    except Exception as e:
        print(f"Status  : DOWN / gak bisa dijangkau")
        print(f"Alasan  : {e}")
        print("Coba cek sinyal papai dulu, terus coba website lain")
    input("\nTekan Enter buat balik ke menu...")

def cek_kecepatan_internet():
    import urllib.request, time
    print("\n=== CEK KECEPATAN INTERNET ===")
    print("Download file tes 5 MB, tunggu ya papai...")
    url = "https://speed.cloudflare.com/__down?bytes=5000000"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        mulai = time.time()
        total = 0
        with urllib.request.urlopen(req, timeout=30) as r:
            while True:
                potong = r.read(65536)
                if not potong:
                    break
                total += len(potong)
        detik = time.time() - mulai
        mbps = (total * 8) / detik / 1000000
        print(f"\nDownload : {total/1000000:.1f} MB dalam {detik:.1f} detik")
        print(f"Kecepatan: {mbps:.2f} Mbps")
        if mbps >= 20:
            print("Kenceng papai, enak buat apa aja")
        elif mbps >= 5:
            print("Lumayan, YouTube HD aman")
        elif mbps >= 1:
            print("Pelan, sabar ya papai")
        else:
            print("Lemot banget, coba pindah tempat cari sinyal")
    except Exception as e:
        print(f"Gagal papai: {e}")
    input("\nTekan Enter buat balik ke menu...")
