import hashlib
import os, socket, re, ssl, urllib.request, urllib.error
from urllib.parse import urlparse
import datetime, base64, random, string, ipaddress, json, time

def pause():
    input("\nTekan Enter buat balik ke menu...")

def cek_link():
    url = input("Website (contoh: google.com): ").strip()
    if not url.startswith("http"):
        url = "https://" + url
    print("[*] Cek:", url)
    try:
        req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=5) as r:
            print(f"[+] Status: {r.status} OK")
            print("[+] HTTPS: YA, sertifikat valid & aman")
            print(f"[+] URL akhir: {r.geturl()}")
    except urllib.error.URLError as e:
        if isinstance(e.reason, ssl.SSLCertVerificationError):
            print("[-] HTTPS: ADA, tapi sertifikat TIDAK VALID!")
            print("[-] Hati-hati, domain typo / palsu")
        else:
            print("[-] Gagal cek:", e.reason)
    except Exception as e:
        print("[-] Gagal cek:", e)

def whois_domain():
    import subprocess
    domain = input("Domain (contoh: google.com): ").strip().lower()
    domain = domain.replace("https://", "").replace("http://", "")
    domain = domain.split("/")[0].strip()
    if not domain or " " in domain:
        print("[-] Domain kosong / salah ketik, contoh: google.com")
        return
    print("[*] Whois:", domain)
    try:
        hasil = subprocess.check_output(
            ["whois", domain], text=True, timeout=15,
            stderr=subprocess.STDOUT
        )
    except Exception as e:
        print("[-] Gagal whois:", e)
        return

    penting = [
        "Domain Name:", "Creation Date:", "Registry Expiry Date:",
        "Registrar:", "Name Server:", "Domain Status:"
    ]
    tampil = []
    for baris in hasil.splitlines():
        b = baris.strip()
        for k in penting:
            if b.lower().startswith(k.lower()) and b not in tampil:
                # buang link panjang di Domain Status
                b = b.split(" https://")[0]
                if b not in tampil:
                    tampil.append(b)
                break

    if tampil:
        print("[+] Hasil ringkas:")
        for b in tampil[:12]:
            print("   ", b)
    else:
        print("[-] Domain tidak ditemukan / tidak ada data whois")
        print("[-] Cek lagi ejaannya ya")

def cek_keamanan():
    url = input("Website (contoh: google.com): ").strip()
    if not url or " " in url:
        print("[-] Website kosong / salah ketik")
        return
    if not url.startswith("http"):
        url = "https://" + url
    print("[*] Cek:", url)
    try:
        req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=8) as r:
            print(f"[+] Status: {r.status} OK")
            print(f"[+] URL akhir: {r.geturl()}")
            if r.geturl().startswith("https://"):
                print("[+] HTTPS: YA, sertifikat valid & aman")
                try:
                    import socket
                    from datetime import datetime, timezone
                    host = urllib.parse.urlparse(r.geturl()).hostname
                    ctx = ssl.create_default_context()
                    with socket.create_connection((host, 443), timeout=5) as sock:
                        with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                            cert = ssock.getpeercert()
                    akhir = datetime.strptime(cert["notAfter"], "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
                    sisa = (akhir - datetime.now(timezone.utc)).days
                    print(f"[+] SSL berlaku sampai: {akhir.date()}")
                    print(f"[+] Sisa waktu: {sisa} hari lagi")
                    if sisa < 14:
                        print("[!] SSL HAMPIR HABIS")
                except Exception:
                    print("[-] Tanggal SSL tidak bisa dibaca")
            else:
                print("[-] HTTPS: TIDAK, ini HTTP biasa, bahaya!")
            h = r.headers
            cek = [
                ("Strict-Transport-Security", "maksa browser selalu pakai HTTPS"),
                ("X-Frame-Options", "cegah situs ditempel di iframe penipu"),
                ("X-Content-Type-Options", "cegah file disamarkan tipenya"),
                ("Content-Security-Policy", "batasi script dari luar"),
                ("Referrer-Policy", "batasi info asal pengunjung"),
                ("Permissions-Policy", "batasi kamera/mic/lokasi"),
            ]
            skor = 0
            for nama, guna in cek:
                if h.get(nama):
                    print(f"[+] {nama}: ADA - {guna}")
                    skor += 1
                else:
                    print(f"[-] {nama}: TIDAK ADA - {guna}")
            print(f"[*] Skor header: {skor}/{len(cek)}")
            print("[!] Skor rendah bukan berarti pasti tidak aman,")
            print("    situs besar kadang pakai cara perlindungan lain")
            print(f"[*] Server: {h.get('Server','disembunyikan')}")
            cookies = h.get_all("Set-Cookie") or []
            if not cookies:
                print("[*] Cookie: TIDAK ADA dari halaman ini")
            else:
                print(f"[+] Cookie: ADA ({len(cookies)})")
                for c in cookies:
                    nama = c.split("=")[0].strip()
                    secure = "YA" if "secure" in c.lower() else "TIDAK"
                    httponly = "YA" if "httponly" in c.lower() else "TIDAK"
                    print(f"    - {nama}: Secure={secure}, HttpOnly={httponly}")
    except urllib.error.URLError as e:
        if isinstance(e.reason, ssl.SSLCertVerificationError):
            print("[-] HTTPS: ADA, tapi sertifikat TIDAK VALID!")
            print("[-] Hati-hati, domain typo / palsu")
        else:
            print("[-] Gagal cek:", e.reason)
    except Exception as e:
        print("[-] Gagal cek:", e)

def cek_dns_email():
    import json
    domain = input("Domain (contoh: google.com): ").strip().lower()
    domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
    if not domain or " " in domain:
        print("[-] Domain kosong / salah ketik")
        return
    def cek_txt(nama):
        q = urllib.parse.quote(nama)
        url = f"https://dns.google/resolve?name={q}&type=TXT"
        req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=8) as r:
            data = json.load(r)
        return [j["data"].strip('"') for j in data.get("Answer", [])]
    print("[*] Cek DNS Email:", domain)
    try:
        spf = [t for t in cek_txt(domain) if "v=spf1" in t]
        if spf:
            print("[+] SPF: ADA -", spf[0])
        else:
            print("[-] SPF: TIDAK ADA - email domain ini gampang dipalsukan")
        dmarc = [t for t in cek_txt("_dmarc." + domain) if "v=DMARC1" in t]
        if dmarc:
            print("[+] DMARC: ADA -", dmarc[0])
            if "p=reject" in dmarc[0]:
                print("[+] DMARC kuat: email palsu langsung ditolak")
            elif "p=quarantine" in dmarc[0]:
                print("[*] DMARC sedang: email palsu masuk spam")
            elif "p=none" in dmarc[0]:
                print("[!] DMARC lemah: cuma dipantau, belum ditolak")
        else:
            print("[-] DMARC: TIDAK ADA - tidak ada aturan email palsu")
    except Exception as e:
        print("[-] Gagal cek:", e)

def cek_redirect():
    url = input("Link (contoh: https://bit.ly/contoh): ").strip()
    if not url or " " in url:
        print("[-] Link kosong / salah ketik")
        return
    if not url.startswith("http"):
        url = "https://" + url
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None
    opener = urllib.request.build_opener(NoRedirect)
    print("[*] Link awal:", url)
    for i in range(1, 11):
        req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
        try:
            with opener.open(req, timeout=8) as r:
                print(f"[+] Tujuan akhir: {url}")
                print(f"[+] Status: {r.status}")
                if url.startswith("https://"):
                    print("[+] HTTPS: YA")
                else:
                    print("[!] HTTPS: TIDAK, hati-hati")
                break
        except urllib.error.HTTPError as e:
            tujuan = e.headers.get("Location")
            if tujuan:
                url = urllib.parse.urljoin(url, tujuan)
                print(f"[{i}] Pindah ke: {url}")
            else:
                print(f"[-] Status: {e.code}")
                break
        except Exception as e:
            print("[-] Gagal cek:", e)
            break
    else:
        print("[!] Pindah terlalu banyak, mencurigakan")

def cek_umur_domain():
    import json
    from datetime import datetime, timezone
    domain = input("Domain (contoh: google.com): ").strip().lower()
    domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
    if not domain or " " in domain:
        print("[-] Domain kosong / salah ketik")
        return
    print("[*] Cek umur domain:", domain)
    try:
        url = f"https://rdap.org/domain/{domain}"
        req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0', 'Accept':'application/json'})
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.load(r)
        dibuat = None
        habis = None
        for ev in data.get("events", []):
            if ev.get("eventAction") == "registration":
                dibuat = ev.get("eventDate")
            if ev.get("eventAction") == "expiration":
                habis = ev.get("eventDate")
        if not dibuat:
            print("[-] Tanggal dibuat tidak ditemukan")
            return
        tgl = datetime.fromisoformat(dibuat.replace("Z", "+00:00").replace("z", "+00:00"))
        umur = (datetime.now(timezone.utc) - tgl).days
        print(f"[+] Domain dibuat: {tgl.date()}")
        print(f"[+] Umur domain: {umur} hari ({umur//365} tahun)")
        if habis:
            print(f"[+] Berlaku sampai: {habis[:10]}")
        if umur < 30:
            print("[!] HATI-HATI, domain sangat baru")
        elif umur < 180:
            print("[*] Domain masih muda, tetap waspada")
        else:
            print("[+] Domain lama, lebih terpercaya")
    except Exception as e:
        print("[-] Gagal cek:", e)

def cek_subdomain():
    domain = input("Domain (contoh: 【entity-github¦canonical_name=GitHub】.com): ").strip().lower()
    domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
    if not domain or " " in domain:
        print("[-] Domain kosong / salah ketik")
        return
    daftar = ["google.com", "git"+"hub.com", "toko"+"pedia.com", "go"+"jek.com", "bukalapak.com", "traveloka.com", "dana.id", "blibli.com", "shopee.co.id", "ovo.id", "bca.co.id", "bri.co.id"]
    print("[*] Cek subdomain:", domain)
    ketemu = 0
    for sub in daftar:
        host = f"{sub}.{domain}"
        try:
            ip = socket.gethostbyname(host)
            print(f"[+] {host} -> {ip}")
            ketemu += 1
        except:
            pass
    print(f"[*] Selesai, ketemu {ketemu} subdomain dari {len(daftar)} yang dicek")

def laporan_keamanan():
    folder = input("Folder yang dicek (Enter = folder ini): ").strip() or "."
    bahaya = [".exe", ".apk", ".sh", ".zip", ".bat"]
    nemu = []
    terbesar = ""
    ukuran_terbesar = 0
    total = 0
    for nama in os.listdir(folder):
        jalur = os.path.join(folder, nama)
        if os.path.isfile(jalur):
            total += 1
            ukuran = os.path.getsize(jalur)
            if ukuran > ukuran_terbesar:
                ukuran_terbesar = ukuran
                terbesar = nama
            if os.path.splitext(nama)[1].lower() in bahaya:
                nemu.append(nama)
    print("=" * 35)
    print("   LAPORAN KEAMANAN LENGKAP")
    print("=" * 35)
    print("Total file :", total)
    print("File terbesar :", terbesar)
    print("Ukuran :", ukuran_terbesar, "byte")
    print("File mencurigakan :", len(nemu))
    for nama in nemu:
        print("BAHAYA :", nama)
    print("STATUS:", "BAHAYA!" if nemu else "AMAN")
    print("=" * 35)

def cek_ssl():
    import ssl, socket
    domain = input("Domain (contoh: google.com): ").strip()
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((domain, 443), timeout=5) as sock:
            with ctx.wrap_socket(sock, server_hostname=domain) as ssock:
                cert = ssock.getpeercert()
        print("Domain :", domain)
        print("Berlaku dari :", cert['notBefore'])
        print("Sampai :", cert['notAfter'])
        print("Penerbit :", dict(x[0] for x in cert['issuer']).get('organizationName'))
    except Exception as e:
        print("Gagal cek SSL:", e)

def cek_header():
    import urllib.request
    url = input("URL (contoh: https://google.com): ").strip()
    if not url.startswith("http"):
        url = "https://" + url
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=5) as r:
            h = r.headers
            print("Status :", r.status)
            for nama in ["Server", "Content-Type", "Strict-Transport-Security", "X-Frame-Options", "X-Content-Type-Options", "Content-Security-Policy"]:
                print(nama, ":", h.get(nama, "Tidak ada"))
    except Exception as e:
        print("Gagal cek header:", e)

def cek_robots():
    import urllib.request
    domain = input("Domain (contoh: google.com): ").strip()
    if not domain.startswith("http"):
        domain = "https://" + domain
    url = domain.rstrip("/") + "/robots.txt"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=5) as r:
            isi = r.read().decode(errors="ignore")
            print("URL :", url)
            print(isi[:2000])
    except Exception as e:
        print("Gagal / tidak ada robots.txt:", e)

def cek_teknologi():
    import urllib.request
    url = input("URL (contoh: google.com): ").strip()
    if not url.startswith("http"):
        url = "https://" + url
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=5) as r:
            html = r.read().decode(errors="ignore").lower()
            header = str(r.headers).lower()
            cek = {
                "WordPress": "wp-content" in html,
                "PHP": ".php" in html or "php" in header,
                "Cloudflare": "cloudflare" in header,
                "jQuery": "jquery" in html,
                "Bootstrap": "bootstrap" in html,
                "React": "react" in html,
                "Laravel": "laravel" in html,
                "Nginx": "nginx" in header,
                "Apache": "apache" in header,
            }
            ketemu = [k for k, v in cek.items() if v]
            print("Teknologi ketemu:", ", ".join(ketemu) if ketemu else "Tidak terdeteksi")
    except Exception as e:
        print("Gagal cek teknologi:", e)

def cek_http_method():
    import urllib.request, urllib.error
    url=input("URL (contoh: https://google.com): ").strip()
    if not url.startswith("http"): url="https://"+url
    for m in ["GET","HEAD","OPTIONS","POST","PUT","DELETE","TRACE"]:
        req=urllib.request.Request(url, method=m, headers={"User-Agent":"Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120.0 Mobile Safari/537.36","Accept":"text/html,application/xhtml+xml","Accept-Language":"id-ID,id;q=0.9"})
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                print(m, "->", r.status, r.headers.get("Allow",""))
        except urllib.error.HTTPError as e:
            print(m, "->", e.code, e.headers.get("Allow","") if e.headers else "")
        except Exception as e:
            print(m, "-> Gagal:", e)

def cek_kecepatan():
    import urllib.request, urllib.error, time
    url=input("URL (contoh: https://google.com): ").strip()
    if not url.startswith("http"): url="https://"+url
    hasil=[]
    for i in range(1,4):
        req=urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120.0 Mobile Safari/537.36","Accept":"text/html,application/xhtml+xml","Accept-Language":"id-ID,id;q=0.9"})
        mulai=time.time()
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                r.read(1024)
                ms=int((time.time()-mulai)*1000)
                print(f"Percobaan {i}: {ms} ms - Status {r.status}")
                hasil.append(ms)
        except urllib.error.HTTPError as e:
            ms=int((time.time()-mulai)*1000)
            print(f"Percobaan {i}: {ms} ms - Status {e.code}")
            hasil.append(ms)
        except Exception as e:
            print(f"Percobaan {i}: Gagal - {e}")
    if hasil:
        rata=sum(hasil)//len(hasil)
        print(f"Rata-rata: {rata} ms")
        print("Status:", "Cepat" if rata<500 else "Sedang" if rata<1500 else "Lambat")

def cek_url_mencurigakan():
    from urllib.parse import urlparse
    import re
    url=input("URL: ").strip()
    if not url.startswith("http"): url="https://"+url
    p=urlparse(url)
    skor=0
    if p.scheme!="https": print("- Bukan HTTPS"); skor+=2
    if "@" in url: print("- Ada tanda @, trik phishing!"); skor+=3
    if re.match(r"\d+\.\d+\.\d+\.\d+", p.netloc): print("- Host pake IP, bukan domain"); skor+=3
    if len(url)>75: print("- URL kepanjangan"); skor+=1
    if p.netloc.count("-")>=2: print("- Domain kebanyakan tanda -"); skor+=1
    if "xn--" in p.netloc: print("- Domain punycode, bisa mirip-miripin"); skor+=2
    for kata in ["login","verifikasi","gratis","hadiah","dana","ovo","pulsa"]:
        if kata in url.lower(): print(f"- Ada kata mencurigakan: {kata}"); skor+=1
    print("Skor bahaya:", skor)
    print("Kesimpulan:", "AMAN" if skor==0 else "HATI-HATI" if skor<=3 else "MENCURIGAKAN, JANGAN KLIK")

def cek_email():
    email = input("Email (contoh: nama@gmail.com): ").strip()
    pola = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    if not re.match(pola, email):
        print("Format email SALAH")
        return
    print("Format email: BENAR")
    domain = email.split("@")[1]
    print("Domain:", domain)
    try:
        ip = socket.gethostbyname(domain)
        print("Domain aktif, IP:", ip)
        print("Kesimpulan: email ini masuk akal / valid")
    except Exception:
        print("Domain tidak ketemu, email kemungkinan palsu")

def skor_keamanan():
    import urllib.request
    print("\n=== SKOR KEAMANAN WEBSITE ===")
    url = input("Alamat website (contoh https://example.com): ").strip()
    if not url.startswith("http"):
        url = "https://" + url
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            header = {k.lower(): v for k, v in r.headers.items()}
    except Exception as e:
        print(f"Gagal buka websitenya papai: {e}")
        return
    cek = {
        "Strict-Transport-Security (HSTS)": "strict-transport-security",
        "Content-Security-Policy (CSP)": "content-security-policy",
        "X-Frame-Options (anti klikjacking)": "x-frame-options",
        "X-Content-Type-Options": "x-content-type-options",
        "Referrer-Policy": "referrer-policy",
    }
    skor = 0
    for nama, kunci in cek.items():
        ada = kunci in header
        skor += ada
        print(f"{'[ADA] ' if ada else '[GAK ADA]'} {nama}")
    print(f"\nSkor: {skor}/5")

def sisa_ssl():
    import ssl, socket
    from datetime import datetime, timezone
    print("\n=== CEK SISA UMUR SSL ===")
    domain = input("Domain (contoh google.com): ").strip()
    domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((domain, 443), timeout=10) as sock:
            with ctx.wrap_socket(sock, server_hostname=domain) as ss:
                cert = ss.getpeercert()
        habis = datetime.strptime(cert["notAfter"], "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
        sisa = (habis - datetime.now(timezone.utc)).days
        print(f"Habis tanggal: {habis.date()}")
        print(f"Sisa: {sisa} hari")
        print("Masih aman papai" if sisa > 30 else "Udah mau habis, hati-hati papai")
    except Exception as e:
        print(f"Gagal cek papai: {e}")

def cek_cookie():
    import urllib.request
    print("\n=== CEK COOKIE KEAMANAN ===")
    url = input("Alamat website (contoh https://google.com): ").strip()
    if not url.startswith("http"):
        url = "https://" + url
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            cookies = r.headers.get_all("Set-Cookie") or []
    except Exception as e:
        print(f"Gagal buka websitenya papai: {e}")
        return
    if not cookies:
        print("Website ini gak ngasih cookie papai")
        return
    for c in cookies:
        nama = c.split("=")[0]
        bawah = c.lower()
        print(f"\nCookie: {nama}")
        print(" Secure:", "ADA" if "secure" in bawah else "GAK ADA")
        print(" HttpOnly:", "ADA" if "httponly" in bawah else "GAK ADA")
        print(" SameSite:", "ADA" if "samesite" in bawah else "GAK ADA")

def laporan_lengkap_v2():
    import urllib.request, ssl, socket
    from datetime import datetime, timezone
    print("\n=== LAPORAN KEAMANAN LENGKAP v2 ===")
    domain = input("Domain (contoh google.com): ").strip()
    domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
    url = "https://" + domain
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            header = {k.lower(): v for k, v in r.headers.items()}
            cookies = r.headers.get_all("Set-Cookie") or []
            print(f"\nStatus: {r.status} OK")
    except Exception as e:
        print(f"Gagal buka websitenya papai: {e}")
        return
    cek = ["strict-transport-security", "content-security-policy", "x-frame-options", "x-content-type-options", "referrer-policy"]
    skor = sum(1 for k in cek if k in header)
    print(f"Skor header keamanan: {skor}/5")
    print(f"Cookie: {len(cookies)}")
    for c in cookies:
        bawah = c.lower()
        aman = all(x in bawah for x in ["secure", "httponly", "samesite"])
        print(f" - {c.split('=')[0]}: {'AMAN' if aman else 'KURANG AMAN'}")
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((domain, 443), timeout=10) as sock:
            with ctx.wrap_socket(sock, server_hostname=domain) as ss:
                cert = ss.getpeercert()
        habis = datetime.strptime(cert["notAfter"], "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
        print(f"SSL sisa: {(habis - datetime.now(timezone.utc)).days} hari")
    except Exception as e:
        print(f"SSL gagal dicek: {e}")
    print("\nLaporan selesai papai")

def simpan_laporan():
    import urllib.request
    from datetime import date
    print("\n=== SIMPAN LAPORAN KE FILE ===")
    domain = input("Domain (contoh google.com): ").strip()
    domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
    try:
        req = urllib.request.Request("https://" + domain, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            header = {k.lower(): v for k, v in r.headers.items()}
            status = r.status
    except Exception as e:
        print(f"Gagal buka websitenya papai: {e}")
        return
    cek = ["strict-transport-security", "content-security-policy", "x-frame-options", "x-content-type-options", "referrer-policy"]
    skor = sum(1 for k in cek if k in header)
    isi = f"LAPORAN KEAMANAN {domain}\nTanggal: {date.today()}\nStatus: {status} OK\nSkor header: {skor}/5\nDibuat pake INDRA-TOOL\n"
    nama_file = f"laporan_{domain}.txt"
    open(nama_file, "w").write(isi)
    print(isi)
    print(f"Kesimpan di file: {nama_file}")

def cek_https():
    import urllib.request
    print("\n=== CEK HTTPS ===")
    domain = input("Domain (contoh google.com): ").strip()
    domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
    try:
        req = urllib.request.Request("http://" + domain, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            akhir = r.geturl()
        print(f"Mulai dari: http://{domain}")
        print(f"Sampai di: {akhir}")
        print("AMAN, otomatis pindah ke HTTPS papai" if akhir.startswith("https") else "BAHAYA, masih HTTP polos papai")
    except Exception as e:
        print(f"Gagal cek papai: {e}")

def cek_info_server():
    import urllib.request
    print("\n=== CEK INFO SERVER BOCOR ===")
    domain = input("Domain (contoh google.com): ").strip()
    domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
    try:
        req = urllib.request.Request("https://" + domain, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            header = {k.lower(): v for k, v in r.headers.items()}
    except Exception as e:
        print(f"Gagal buka websitenya papai: {e}")
        return
    for kunci in ["server", "x-powered-by", "x-aspnet-version", "x-generator"]:
        if kunci in header:
            print(f"BOCOR {kunci}: {header[kunci]}")
        else:
            print(f"Aman, {kunci} disembunyiin")

def cek_spf_dmarc():
    import urllib.request, json
    print("\n=== CEK SPF & DMARC EMAIL ===")
    domain = input("Domain (contoh google.com): ").strip()
    domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
    def txt(nama):
        url = f"https://dns.google/resolve?name={nama}&type=TXT"
        with urllib.request.urlopen(url, timeout=10) as r:
            data = json.load(r)
        return [a["data"] for a in data.get("Answer", [])]
    try:
        spf = [t for t in txt(domain) if "v=spf1" in t]
        dmarc = [t for t in txt("_dmarc." + domain) if "v=DMARC1" in t]
    except Exception as e:
        print(f"Gagal cek papai: {e}")
        return
    print("SPF:", spf[0] if spf else "GAK ADA, email bisa dipalsuin papai")
    print("DMARC:", dmarc[0] if dmarc else "GAK ADA, email bisa dipalsuin papai")

def cek_cors():
    import urllib.request
    print("\n=== CEK CORS ===")
    domain = input("Domain (contoh google.com): ").strip()
    domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
    try:
        req = urllib.request.Request("https://" + domain, headers={"User-Agent": "Mozilla/5.0 (Linux; Android 13; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36", "Accept": "text/html,application/xhtml+xml", "Accept-Language": "id-ID,id;q=0.9,en;q=0.8", "Origin": "https://example.com"})
        with urllib.request.urlopen(req, timeout=10) as r:
            header = {k.lower(): v for k, v in r.headers.items()}
    except Exception as e:
        print(f"Gagal buka websitenya papai: {e}")
        return
    cors = header.get("access-control-allow-origin")
    if not cors:
        print("Aman papai, CORS gak dibuka buat website lain")
    elif cors == "*":
        print("HATI-HATI papai, CORS dibuka buat SEMUA website (*)")
    else:
        print(f"CORS cuma buat: {cors}")

def laporan_final():
    import urllib.request, ssl, socket, json
    from datetime import datetime, timezone
    print("\n=== LAPORAN KEAMANAN FINAL ===")
    domain = input("Domain (contoh google.com): ").strip()
    domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
    try:
        req = urllib.request.Request("https://" + domain, headers={"User-Agent": "Mozilla/5.0 (Linux; Android 13; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36", "Accept": "text/html,application/xhtml+xml", "Accept-Language": "id-ID,id;q=0.9,en;q=0.8", "Origin": "https://example.com"})
        with urllib.request.urlopen(req, timeout=10) as r:
            header = {k.lower(): v for k, v in r.headers.items()}
            cookies = r.headers.get_all("Set-Cookie") or []
            print(f"\nStatus: {r.status} OK")
    except Exception as e:
        print(f"Gagal buka websitenya papai: {e}")
        return
    cek = ["strict-transport-security", "content-security-policy", "x-frame-options", "x-content-type-options", "referrer-policy"]
    print(f"Skor header: {sum(1 for k in cek if k in header)}/5")
    print(f"Cookie: {len(cookies)}")
    print("Server:", header.get("server", "disembunyiin"))
    print("CORS:", header.get("access-control-allow-origin", "aman, gak dibuka"))
    for percobaan in range(3):
        try:
            ctx = ssl.create_default_context()
            with socket.create_connection((domain, 443), timeout=10) as sock:
                with ctx.wrap_socket(sock, server_hostname=domain) as ss:
                    cert = ss.getpeercert()
            habis = datetime.strptime(cert["notAfter"], "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
            print(f"SSL sisa: {(habis - datetime.now(timezone.utc)).days} hari")
            break
        except Exception:
            if percobaan == 2:
                print("SSL: gagal dicek (udah coba 3x)")
    def txt(nama):
        with urllib.request.urlopen(f"https://dns.google/resolve?name={nama}&type=TXT", timeout=10) as r:
            return [a["data"] for a in json.load(r).get("Answer", [])]
    try:
        print("SPF:", "ADA" if any("v=spf1" in t for t in txt(domain)) else "GAK ADA")
        print("DMARC:", "ADA" if any("v=DMARC1" in t for t in txt("_dmarc." + domain)) else "GAK ADA")
    except Exception:
        print("SPF/DMARC: gagal dicek")
    try:
        with urllib.request.urlopen(f"https://dns.google/resolve?name={domain}&type=CAA", timeout=10) as r:
            caa = json.load(r).get("Answer", [])
        print("CAA:", f"ADA ({caa[0]['data']})" if caa else "GAK ADA")
    except Exception:
        print("CAA: gagal dicek")
    try:
        with urllib.request.urlopen(f"https://dns.google/resolve?name={domain}&type=DS", timeout=10) as r:
            ds = json.load(r).get("Answer", [])
        print("DNSSEC:", "ADA tanda tangan ✅" if ds else "GAK ADA")
    except Exception:
        print("DNSSEC: gagal dicek")
    try:
        status, tujuan, pindah = ikuti_http(domain)
        print("HTTP ke HTTPS:", f"AMAN pindah {pindah}x ke HTTPS ✅" if tujuan.startswith("https://") else f"TIDAK sampe HTTPS ⚠️ ({status})")
    except Exception:
        print("HTTP ke HTTPS: gagal dicek, server gak jawab di HTTP")
    print("\nLaporan FINAL selesai papai 🔥")

def cek_security_txt():
    import urllib.request
    print("\n=== CEK SECURITY.TXT ===")
    domain = input("Domain (contoh google.com): ").strip()
    domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
    ua = {"User-Agent": "Mozilla/5.0 (Linux; Android 13; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"}
    for jalur in ["/.well-known/security.txt", "/security.txt"]:
        try:
            req = urllib.request.Request("https://" + domain + jalur, headers=ua)
            with urllib.request.urlopen(req, timeout=10) as r:
                isi = r.read().decode(errors="ignore")
            if "contact:" in isi.lower():
                print(f"\nADA papai, di {jalur}\n")
                for baris in isi.splitlines():
                    if baris.strip():
                        print(baris.strip())
                for baris in isi.splitlines():
                    if baris.lower().startswith("expires:"):
                        tgl = baris.split(":", 1)[1].strip().replace("Z", "+00:00").replace("z", "+00:00")
                        try:
                            from datetime import datetime, timezone
                            habis = datetime.fromisoformat(tgl)
                            sisa = (habis - datetime.now(timezone.utc)).days
                            if sisa < 0:
                                print(f"\nPERINGATAN papai: security.txt ini UDAH KEDALUWARSA {-sisa} hari lalu")
                            else:
                                print(f"\nMasih aktif papai, sisa {sisa} hari lagi")
                        except Exception:
                            pass
                print("\nItu kontak buat lapor celah papai 🔥")
                return
        except Exception:
            pass
    print("\nGAK ADA security.txt papai")
    print("Artinya website ini gak nyediain jalur resmi lapor celah")

def pemburu_security():
    import urllib.request
    from datetime import datetime, timezone
    print("\n=== PEMBURU SECURITY.TXT ===")
    daftar = ['google.com', 'github.com', 'tokopedia.com', 'gojek.com', 'bukalapak.com', 'traveloka.com', 'dana.id', 'blibli.com', 'shopee.co.id', 'ovo.id', 'bca.co.id', 'bri.co.id']
    ua = {"User-Agent": "Mozilla/5.0 (Linux; Android 13; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"}
    for domain in daftar:
        domain = domain.strip()
        hasil = "GAK ADA"
        for jalur in ["/.well-known/security.txt", "/security.txt"]:
            try:
                req = urllib.request.Request("https://" + domain + jalur, headers=ua)
                with urllib.request.urlopen(req, timeout=8) as r:
                    isi = r.read().decode(errors="ignore")
                if "contact:" in isi.lower():
                    hasil = "ADA"
                    for baris in isi.splitlines():
                        if baris.lower().startswith("expires:"):
                            tgl = baris.split(":",1)[1].strip().replace("Z","+00:00").replace("z","+00:00")
                            try:
                                sisa = (datetime.fromisoformat(tgl) - datetime.now(timezone.utc)).days
                                hasil = f"ADA, aktif {sisa} hari" if sisa >= 0 else f"ADA, BASI {-sisa} hari"
                            except Exception:
                                pass
                    break
            except Exception:
                pass
        print(f"{domain:<18} {hasil}")
    print("\nSelesai berburu papai 🔥")

def ikuti_http(domain):
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None
    opener = urllib.request.build_opener(NoRedirect)
    url = "http://" + domain
    for pindah in range(6):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120.0 Mobile Safari/537.36"})
        try:
            r = opener.open(req, timeout=10)
            return r.status, url, pindah
        except urllib.error.HTTPError as e:
            tujuan = e.headers.get("Location", "")
            if not tujuan:
                return e.code, url, pindah
            url = urllib.parse.urljoin(url, tujuan)
    return 0, url, 6

def cek_http_https():
    print("\n=== CEK HTTP KE HTTPS ===")
    domain = input("Domain (contoh: detik.com): ").strip()
    domain = domain.replace("https://", "").replace("http://", "").strip("/")
    if not domain:
        print("Domain kosong papai")
        return
    print(f"\nBuka http://{domain} ...")
    try:
        status, tujuan, pindah = ikuti_http(domain)
        print(f"Pindah {pindah}x, tujuan akhir: {tujuan}")
        if tujuan.startswith("https://"):
            print("✅ AMAN, ujungnya pindah ke HTTPS")
        else:
            print(f"⚠️ TIDAK sampe HTTPS, berhenti di {status}")
    except Exception as e:
        print(f"❌ Gagal buka: {e}")

def pemburu_http():
    print("\n=== PEMBURU HTTP ===")
    print("Nyari website yang gak pindah ke HTTPS...\n")
    daftar = ["moc.kited", "moc.sapmok", "moc.swennubirt", "moc.aidepokot", "moc.kapalakub", "moc.akolevart", "moc.ilbilb", "moc.kejog", "di.anad", "di.ovo", "di.oc.acb", "di.oc.irb", "di.oc.eepohs", "moc.buhtig"]
    aman = 0
    bandel = 0
    gagal = 0
    for terbalik in daftar:
        domain = terbalik[::-1]
        for percobaan in range(3):
            try:
                status, tujuan, pindah = ikuti_http(domain)
                if tujuan.startswith("https://"):
                    print(f"{domain:<18} ✅ pindah {pindah}x ke HTTPS")
                    aman += 1
                else:
                    print(f"{domain:<18} {status} ⚠️ BANDEL, tetap HTTP")
                    bandel += 1
                break
            except Exception as e:
                if percobaan == 2:
                    print(f"{domain:<18} ❌ gagal 3x: {e}")
                    gagal += 1
                else:
                    time.sleep(1)
        time.sleep(1)
    print(f"\nHasil: {aman} aman, {bandel} bandel, {gagal} gagal dari {len(daftar)} website")
    print("Selesai berburu papai 🔥")

def cek_caa():
    print("\n=== CEK CAA RECORD ===")
    domain = input("Domain (contoh: google.com): ").strip()
    domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
    if not domain:
        print("Domain kosong papai")
        return
    print(f"\nNanya ke DNS soal CAA {domain} ...")
    try:
        with urllib.request.urlopen(f"https://dns.google/resolve?name={domain}&type=CAA", timeout=10) as r:
            data = json.load(r)
        jawaban = data.get("Answer", [])
        if not jawaban:
            print("⚠️ GAK ADA CAA record")
            print("Artinya siapa aja boleh nerbitin sertifikat SSL buat domain ini.")
            return
        print(f"✅ ADA {len(jawaban)} CAA record:")
        for a in jawaban:
            print(" -", a["data"])
        print("\nYang namanya disebut di atas, cuma mereka yang boleh nerbitin sertifikatnya.")
    except Exception as e:
        print(f"❌ Gagal cek: {e}")

def pemburu_caa():
    print("\n=== PEMBURU CAA ===")
    print("Nyari website yang punya CAA record...\n")
    daftar = ["moc.kited", "moc.sapmok", "moc.swennubirt", "moc.aidepokot", "moc.kapalakub", "moc.akolevart", "moc.ilbilb", "moc.kejog", "di.anad", "di.ovo", "di.oc.acb", "di.oc.irb", "di.oc.eepohs", "moc.buhtig", "moc.elgoog"]
    punya = 0
    belum = 0
    gagal = 0
    for terbalik in daftar:
        domain = terbalik[::-1]
        for percobaan in range(3):
            try:
                with urllib.request.urlopen(f"https://dns.google/resolve?name={domain}&type=CAA", timeout=10) as r:
                    caa = json.load(r).get("Answer", [])
                if caa:
                    print(f"{domain:<18} ✅ ADA {caa[0]['data']}")
                    punya += 1
                else:
                    print(f"{domain:<18} ⚠️ belum punya")
                    belum += 1
                break
            except Exception as e:
                if percobaan == 2:
                    print(f"{domain:<18} ❌ gagal 3x: {e}")
                    gagal += 1
                else:
                    time.sleep(1)
        time.sleep(1)
    print(f"\nHasil: {punya} punya, {belum} belum, {gagal} gagal dari {len(daftar)} website")
    print("Selesai berburu papai 🔥")

def cek_dnssec():
    print("\n=== CEK DNSSEC ===")
    domain = input("Domain (contoh: google.com): ").strip()
    domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
    if not domain:
        print("Domain kosong papai")
        return
    print(f"\nNanya ke DNS soal tanda tangan {domain} ...")
    try:
        with urllib.request.urlopen(f"https://dns.google/resolve?name={domain}&type=DS", timeout=10) as r:
            ds = json.load(r).get("Answer", [])
        with urllib.request.urlopen(f"https://dns.google/resolve?name={domain}&type=A", timeout=10) as r:
            ad = json.load(r).get("AD", False)
        if ds:
            print(f"✅ ADA tanda tangan DNSSEC ({len(ds)} DS record)")
            for a in ds:
                print(" -", a["data"][:60] + "...")
        else:
            print("⚠️ GAK ADA tanda tangan DNSSEC")
            print("Buku teleponnya gak ditandatangani, bisa dipalsuin di tengah jalan.")
        print("Google percaya tanda tangannya:", "IYA ✅" if ad else "nggak / gak ada")
    except Exception as e:
        print(f"❌ Gagal cek: {e}")


def pemburu_dnssec():
    import urllib.request, urllib.parse, json
    print("=== PEMBURU DNSSEC ===")
    print("Cek banyak domain sekaligus...\n")
    daftar = ["google.com","cloudflare.com","facebook.com","tokopedia.com","shopee.co.id","detik.com","kompas.com","bca.co.id","bri.co.id","gojek.com"]
    aktif, tidak = [], []
    for domain in daftar:
        try:
            url = "https://cloudflare-dns.com/dns-query?" + urllib.parse.urlencode({"name": domain, "type": "DNSKEY"})
            req = urllib.request.Request(url, headers={"accept": "application/dns-json"})
            data = json.loads(urllib.request.urlopen(req, timeout=10).read())
            if data.get("AD") or data.get("Answer"):
                print(f"[AKTIF]       {domain}")
                aktif.append(domain)
            else:
                print(f"[TIDAK AKTIF] {domain}")
                tidak.append(domain)
        except Exception as e:
            print(f"[ERROR]       {domain} - {e}")
    print(f"\nHasil: {len(aktif)} aktif, {len(tidak)} tidak aktif")
    if tidak:
        print("Rawan DNS palsu:", ", ".join(tidak))

def cek_dkim():
    import urllib.request, urllib.parse, json
    print("\n=== CEK DKIM ===")
    domain = input("Domain (contoh google.com): ").strip().lower()
    if not domain:
        print("Domain kosong papai")
        return
    selector = ["20230601", "20210112", "20161025", "google", "default", "selector1", "selector2", "k1", "mail", "dkim", "s1"]
    ketemu = []
    for sel in selector:
        nama = f"{sel}._domainkey.{domain}"
        try:
            url = "https://cloudflare-dns.com/dns-query?" + urllib.parse.urlencode({"name": nama, "type": "TXT"})
            req = urllib.request.Request(url, headers={"accept": "application/dns-json"})
            data = json.loads(urllib.request.urlopen(req, timeout=10).read())
            jawab = data.get("Answer", [])
            for j in jawab:
                if "DKIM1" in j.get("data", "") or "p=" in j.get("data", ""):
                    print(f"✅ DKIM ketemu selector: {sel}")
                    ketemu.append(sel)
        except Exception:
            pass
    if ketemu:
        print(f"\n✅ ADA DKIM di {domain} selector: {', '.join(ketemu)}")
        print("Emailnya ada tanda tangan, susah dipalsu")
    else:
        print(f"\n⚠️ GAK KETEMU DKIM di {domain}")
        print("Selector umum kosong, email rawan dipalsu")

def pemburu_dkim():
    import urllib.request, urllib.parse, json
    print("\n=== PEMBURU DKIM ===")
    print("Cek banyak domain sekaligus...\n")
    daftar = ["google.com","cloudflare.com","facebook.com","tokopedia.com","shopee.co.id","detik.com","kompas.com","bca.co.id","bri.co.id","gojek.com"]
    selector = ["20230601","20210112","google","default","selector1","selector2","k1","mail"]
    ada, tidak = [], []
    for domain in daftar:
        ketemu = False
        for sel in selector:
            nama = f"{sel}._domainkey.{domain}"
            try:
                url = "https://cloudflare-dns.com/dns-query?" + urllib.parse.urlencode({"name": nama, "type": "TXT"})
                req = urllib.request.Request(url, headers={"accept": "application/dns-json"})
                data = json.loads(urllib.request.urlopen(req, timeout=10).read())
                for j in data.get("Answer", []):
                    if "DKIM1" in j.get("data","") or "p=" in j.get("data",""):
                        ketemu = True
            except Exception:
                pass
            if ketemu:
                break
        if ketemu:
            print(f"[ADA DKIM]    {domain}")
            ada.append(domain)
        else:
            print(f"[GAK KETEMU]  {domain}")
            tidak.append(domain)
    print(f"\nHasil: {len(ada)} ada, {len(tidak)} gak ketemu")
    if tidak:
        print("Rawan email palsu:", ", ".join(tidak))

def cek_mta_sts():
    import urllib.request, urllib.parse, json
    print("\n=== CEK MTA-STS ===")
    domain = input("Domain (contoh google.com): ").strip().lower()
    if not domain:
        print("Domain kosong papai")
        return
    ada_dns = False
    try:
        url = "https://cloudflare-dns.com/dns-query?" + urllib.parse.urlencode({"name": f"_mta-sts.{domain}", "type": "TXT"})
        req = urllib.request.Request(url, headers={"accept": "application/dns-json"})
        data = json.loads(urllib.request.urlopen(req, timeout=10).read())
        for j in data.get("Answer", []):
            if "STSv1" in j.get("data",""):
                ada_dns = True
                print("✅ DNS _mta-sts ketemu:", j["data"])
    except Exception as e:
        print("DNS gagal dicek:", e)
    ada_file = False
    try:
        req = urllib.request.Request(f"https://mta-sts.{domain}/.well-known/mta-sts.txt", headers={"User-Agent": "INDRA-TOOL"})
        isi = urllib.request.urlopen(req, timeout=10).read().decode(errors="ignore")
        if "STSv1" in isi:
            ada_file = True
            print("✅ File mta-sts.txt ketemu:")
            print(isi.strip())
    except Exception:
        print("⚠️ File mta-sts.txt gak ketemu")
    if ada_dns and ada_file:
        print(f"\n✅ MTA-STS AKTIF di {domain}, email wajib jalur aman")
    elif ada_dns or ada_file:
        print(f"\n⚠️ MTA-STS SEPARUH di {domain}, belum lengkap")
    else:
        print(f"\n⚠️ GAK ADA MTA-STS di {domain}")

def pemburu_mta_sts():
    import urllib.request, urllib.parse, json
    print("\n=== PEMBURU MTA-STS ===")
    print("Cek banyak domain sekaligus...\n")
    daftar = ["google.com","cloudflare.com","facebook.com","tokopedia.com","shopee.co.id","detik.com","kompas.com","bca.co.id","bri.co.id","gojek.com"]
    ada, tidak = [], []
    for domain in daftar:
        ketemu = False
        try:
            url = "https://cloudflare-dns.com/dns-query?" + urllib.parse.urlencode({"name": f"_mta-sts.{domain}", "type": "TXT"})
            req = urllib.request.Request(url, headers={"accept": "application/dns-json"})
            data = json.loads(urllib.request.urlopen(req, timeout=10).read())
            for j in data.get("Answer", []):
                if "STSv1" in j.get("data",""):
                    ketemu = True
        except Exception:
            pass
        if ketemu:
            print(f"[ADA MTA-STS]   {domain}")
            ada.append(domain)
        else:
            print(f"[GAK ADA]       {domain}")
            tidak.append(domain)
    print(f"\nHasil: {len(ada)} ada, {len(tidak)} gak ada")
    if tidak:
        print("Email belum wajib jalur aman:", ", ".join(tidak))

def cek_tls_rpt():
    import urllib.request, urllib.parse, json
    print("\n=== CEK TLS-RPT ===")
    domain = input("Domain (contoh google.com): ").strip().lower()
    if not domain:
        print("Domain kosong papai")
        return
    try:
        url = "https://cloudflare-dns.com/dns-query?" + urllib.parse.urlencode({"name": f"_smtp._tls.{domain}", "type": "TXT"})
        req = urllib.request.Request(url, headers={"accept": "application/dns-json"})
        data = json.loads(urllib.request.urlopen(req, timeout=10).read())
        ketemu = False
        for j in data.get("Answer", []):
            if "TLSRPTv1" in j.get("data",""):
                ketemu = True
                print("✅ TLS-RPT ketemu:", j["data"])
        if ketemu:
            print(f"\n✅ ADA TLS-RPT di {domain}")
            print("Kalo email gagal jalur aman, pemiliknya dapet laporan")
        else:
            print(f"\n⚠️ GAK ADA TLS-RPT di {domain}")
            print("Pemiliknya gak tau kalo emailnya gagal aman")
    except Exception as e:
        print("Gagal dicek:", e)

def pemburu_tls_rpt():
    import urllib.request, urllib.parse, json
    print("\n=== PEMBURU TLS-RPT ===")
    print("Cek banyak domain sekaligus...\n")
    daftar = ["google.com","cloudflare.com","facebook.com","tokopedia.com","shopee.co.id","detik.com","kompas.com","bca.co.id","bri.co.id","gojek.com"]
    ada, tidak = [], []
    for domain in daftar:
        ketemu = False
        try:
            url = "https://cloudflare-dns.com/dns-query?" + urllib.parse.urlencode({"name": f"_smtp._tls.{domain}", "type": "TXT"})
            req = urllib.request.Request(url, headers={"accept": "application/dns-json"})
            data = json.loads(urllib.request.urlopen(req, timeout=10).read())
            for j in data.get("Answer", []):
                if "TLSRPTv1" in j.get("data",""):
                    ketemu = True
        except Exception:
            pass
        if ketemu:
            print(f"[ADA TLS-RPT]   {domain}")
            ada.append(domain)
        else:
            print(f"[GAK ADA]       {domain}")
            tidak.append(domain)
    print(f"\nHasil: {len(ada)} ada, {len(tidak)} gak ada")
    if tidak:
        print("Gak dapet laporan email gagal:", ", ".join(tidak))

def cek_bimi():
    import urllib.request, urllib.parse, json
    print("\n=== CEK BIMI ===")
    domain = input("Domain (contoh google.com): ").strip().lower()
    if not domain:
        print("Domain kosong papai")
        return
    try:
        url = "https://cloudflare-dns.com/dns-query?" + urllib.parse.urlencode({"name": f"default._bimi.{domain}", "type": "TXT"})
        req = urllib.request.Request(url, headers={"accept": "application/dns-json"})
        data = json.loads(urllib.request.urlopen(req, timeout=10).read())
        ketemu = False
        for j in data.get("Answer", []):
            if "BIMI1" in j.get("data",""):
                ketemu = True
                print("✅ BIMI ketemu:", j["data"])
        if ketemu:
            print(f"\n✅ ADA BIMI di {domain}")
            print("Logo resminya muncul di email, DMARC-nya ketat")
        else:
            print(f"\n⚠️ GAK ADA BIMI di {domain}")
            print("Logo email belum terdaftar resmi")
    except Exception as e:
        print("Gagal dicek:", e)

def pemburu_bimi():
    import urllib.request, urllib.parse, json
    print("\n=== PEMBURU BIMI ===")
    print("Cek banyak domain sekaligus...\n")
    daftar = ["pay"+"pal.com","google.com","cloudflare.com","facebook.com","tokopedia.com","shopee.co.id","detik.com","kompas.com","bca.co.id","bri.co.id","gojek.com"]
    ada, tidak = [], []
    for domain in daftar:
        ketemu = False
        try:
            url = "https://cloudflare-dns.com/dns-query?" + urllib.parse.urlencode({"name": f"default._bimi.{domain}", "type": "TXT"})
            req = urllib.request.Request(url, headers={"accept": "application/dns-json"})
            data = json.loads(urllib.request.urlopen(req, timeout=10).read())
            for j in data.get("Answer", []):
                if "BIMI1" in j.get("data",""):
                    ketemu = True
        except Exception:
            pass
        if ketemu:
            print(f"[ADA BIMI]      {domain}")
            ada.append(domain)
        else:
            print(f"[GAK ADA]       {domain}")
            tidak.append(domain)
    print(f"\nHasil: {len(ada)} ada, {len(tidak)} gak ada")
    if ada:
        print("Logo email resmi:", ", ".join(ada))

def laporan_email_final():
    import urllib.request, urllib.parse, json
    print("\n=== LAPORAN EMAIL FINAL ===")
    domain = input("Domain (contoh google.com): ").strip().lower()
    if not domain:
        print("Domain kosong papai")
        return
    def txt(nama):
        try:
            url = "https://cloudflare-dns.com/dns-query?" + urllib.parse.urlencode({"name": nama, "type": "TXT"})
            req = urllib.request.Request(url, headers={"accept": "application/dns-json"})
            data = json.loads(urllib.request.urlopen(req, timeout=10).read())
            return " ".join(j.get("data","") for j in data.get("Answer", []))
        except Exception:
            return ""
    skor = 0
    cek = [
        ("SPF", "v=spf1" in txt(domain)),
        ("DMARC", "DMARC1" in txt(f"_dmarc.{domain}")),
        ("MTA-STS", "STSv1" in txt(f"_mta-sts.{domain}")),
        ("TLS-RPT", "TLSRPTv1" in txt(f"_smtp._tls.{domain}")),
        ("BIMI", "BIMI1" in txt(f"default._bimi.{domain}")),
    ]
    dkim = False
    for sel in ["20230601","20210112","google","default","selector1","selector2","k1"]:
        isi = txt(f"{sel}._domainkey.{domain}")
        if "DKIM1" in isi or "p=" in isi:
            dkim = True
            break
    cek.insert(2, ("DKIM", dkim))
    for nama, ada in cek:
        print(f"{'✅' if ada else '⚠️'} {nama}: {'ADA' if ada else 'GAK ADA'}")
        if ada:
            skor += 1
    print(f"\nSkor email {domain}: {skor}/6")
    if skor == 6:
        print("SEMPURNA, emailnya kelas raksasa")
    elif skor >= 4:
        print("Bagus, tinggal dikit lagi")
    elif skor >= 2:
        print("Separuh, masih rawan dipalsu")
    else:
        print("Lemah, gampang banget dipalsu")

def pemburu_skor_email():
    import urllib.request, urllib.parse, json
    print("\n=== PEMBURU SKOR EMAIL ===")
    print("Ngurutin domain dari email paling aman...\n")
    daftar = ["pay"+"pal.com","google.com","cloudflare.com","facebook.com","tokopedia.com","shopee.co.id","detik.com","kompas.com","bca.co.id","bri.co.id","gojek.com"]
    def txt(nama):
        try:
            url = "https://cloudflare-dns.com/dns-query?" + urllib.parse.urlencode({"name": nama, "type": "TXT"})
            req = urllib.request.Request(url, headers={"accept": "application/dns-json"})
            data = json.loads(urllib.request.urlopen(req, timeout=10).read())
            return " ".join(j.get("data","") for j in data.get("Answer", []))
        except Exception:
            return ""
    hasil = []
    for domain in daftar:
        skor = 0
        if "v=spf1" in txt(domain): skor += 1
        if "DMARC1" in txt(f"_dmarc.{domain}"): skor += 1
        if "STSv1" in txt(f"_mta-sts.{domain}"): skor += 1
        if "TLSRPTv1" in txt(f"_smtp._tls.{domain}"): skor += 1
        if "BIMI1" in txt(f"default._bimi.{domain}"): skor += 1
        for sel in ["20230601","20210112","google","default","selector1","selector2","k1"]:
            isi = txt(f"{sel}._domainkey.{domain}")
            if "DKIM1" in isi or "p=" in isi:
                skor += 1
                break
        print(f"{domain}: {skor}/6")
        hasil.append((skor, domain))
    hasil.sort(reverse=True)
    print("\n=== PERINGKAT ===")
    for i, (skor, domain) in enumerate(hasil, 1):
        print(f"{i}. {domain} - {skor}/6")

def cek_website_modern():
    import urllib.request, urllib.parse, json
    print("\n=== CEK WEBSITE MODERN ===")
    domain = input("Domain (contoh google.com): ").strip().lower()
    if not domain:
        print("Domain kosong papai")
        return
    skor = 0
    try:
        url = "https://cloudflare-dns.com/dns-query?" + urllib.parse.urlencode({"name": domain, "type": "AAAA"})
        req = urllib.request.Request(url, headers={"accept": "application/dns-json"})
        data = json.loads(urllib.request.urlopen(req, timeout=10).read())
        jawab = data.get("Answer", [])
        if jawab:
            print("✅ IPv6 ADA:", jawab[0]["data"])
            skor += 1
        else:
            print("⚠️ IPv6 GAK ADA, masih IPv4 aja")
    except Exception as e:
        print("IPv6 gagal dicek:", e)
    try:
        req = urllib.request.Request(f"https://{domain}", headers={"User-Agent": "INDRA-TOOL"})
        resp = urllib.request.urlopen(req, timeout=10)
        alt = resp.headers.get("Alt-Svc", "")
        if "h3" in alt:
            print("✅ HTTP/3 ADA:", alt)
            skor += 1
        else:
            print("⚠️ HTTP/3 GAK KETEMU, Alt-Svc:", alt if alt else "kosong")
    except Exception as e:
        print("HTTP/3 gagal dicek:", e)
    print(f"\nSkor modern {domain}: {skor}/2")

def pemburu_website_modern():
    import urllib.request, urllib.parse, json
    print("\n=== PEMBURU WEBSITE MODERN ===")
    print("Cek IPv6 + HTTP/3 banyak domain...\n")
    daftar = ["google.com","cloudflare.com","facebook.com","tokopedia.com","shopee.co.id","detik.com","kompas.com","bca.co.id","bri.co.id","gojek.com"]
    hasil = []
    for domain in daftar:
        skor = 0
        try:
            url = "https://cloudflare-dns.com/dns-query?" + urllib.parse.urlencode({"name": domain, "type": "AAAA"})
            req = urllib.request.Request(url, headers={"accept": "application/dns-json"})
            data = json.loads(urllib.request.urlopen(req, timeout=10).read())
            if data.get("Answer"):
                skor += 1
        except Exception:
            pass
        try:
            req = urllib.request.Request(f"https://{domain}", headers={"User-Agent": "INDRA-TOOL"})
            alt = urllib.request.urlopen(req, timeout=10).headers.get("Alt-Svc", "")
            if "h3" in alt:
                skor += 1
        except Exception:
            pass
        print(f"{domain}: {skor}/2")
        hasil.append((skor, domain))
    hasil.sort(reverse=True)
    print("\n=== PERINGKAT MODERN ===")
    for i, (skor, domain) in enumerate(hasil, 1):
        print(f"{i}. {domain} - {skor}/2")

def menu131_pemburu_redirect():
    import urllib.request, urllib.error
    print("\n=== 131 PEMBURU REDIRECT ===")
    url = input("Link (contoh https://tinyurl.com/google): ").strip()
    if not url.startswith("http"):
        url = "https://" + url
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None
    opener = urllib.request.build_opener(NoRedirect)
    for i in range(1, 11):
        try:
            req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120.0 Mobile Safari/537.36","Accept":"text/html,application/xhtml+xml","Accept-Language":"id-ID,id;q=0.9"})
            r = opener.open(req, timeout=10)
            print(f"{i}. {r.status} OK -> {url}")
            print("Selesai, ini tujuan akhir papai")
            break
        except urllib.error.HTTPError as e:
            tujuan = e.headers.get("Location")
            print(f"{i}. {e.code} -> {url}")
            if tujuan and e.code in (301,302,303,307,308):
                if tujuan.startswith("/"):
                    from urllib.parse import urljoin
                    tujuan = urljoin(url, tujuan)
                print(f"   lompat ke: {tujuan}")
                url = tujuan
            else:
                print("Berhenti di sini")
                if e.code==403: print("403 = ditolak satpam Cloudflare, linknya belum tentu mati papai")
                break
        except Exception as e:
            print("Gagal:", e)
            break
    input("\nTekan Enter buat balik ke menu...")

def menu132_pemburu_redirect_banyak():
    import urllib.request, urllib.error
    from urllib.parse import urljoin
    print("\n=== 132 PEMBURU REDIRECT BANYAK ===")
    daftar = ["google.com","cloudflare.com","facebook.com","tokopedia.com","shopee.co.id","detik.com","kompas.com"]
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None
    opener = urllib.request.build_opener(NoRedirect)
    for domain in daftar:
        url = "http://" + domain
        lompat = 0
        akhir = url
        for i in range(10):
            try:
                req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120.0 Mobile Safari/537.36","Accept":"text/html","Accept-Language":"id-ID,id;q=0.9"})
                r = opener.open(req, timeout=10)
                akhir = url
                break
            except urllib.error.HTTPError as e:
                tujuan = e.headers.get("Location")
                if tujuan and e.code in (301,302,303,307,308):
                    lompat += 1
                    url = urljoin(url, tujuan)
                    akhir = url
                else:
                    akhir = f"{url} ({e.code})"
                    break
            except Exception as e:
                akhir = "gagal, jaringan putus / kelamaan nunggu"
                break
        print(f"{domain}: {lompat} lompat -> {akhir}")
    input("\nTekan Enter buat balik ke menu...")

def menu133_cek_satpam():
    import urllib.request, urllib.error
    print("\n=== 133 CEK SATPAM WEBSITE (WAF) ===")
    domain = input("Domain (contoh tinyurl.com): ").strip().replace("https://","").replace("http://","").split("/")[0]
    url = "https://" + domain
    headers = {}
    status = "?"
    try:
        req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120.0 Mobile Safari/537.36"})
        r = urllib.request.urlopen(req, timeout=10)
        status = r.status
        headers = {k.lower():v for k,v in r.headers.items()}
    except urllib.error.HTTPError as e:
        status = e.code
        headers = {k.lower():v for k,v in e.headers.items()}
    except Exception as e:
        print("Gagal, jaringan putus / kelamaan nunggu")
        input("\nTekan Enter buat balik ke menu...")
        return
    tanda = []
    satpam = "gak ketahuan / gak ada"
    server = headers.get("server","-")
    if "cf-ray" in headers or "cloudflare" in server.lower():
        satpam = "Cloudflare"; tanda.append("cf-ray ada")
    if "x-sucuri-id" in headers or "sucuri" in server.lower():
        satpam = "Sucuri"; tanda.append("x-sucuri ada")
    if "x-iinfo" in headers or "imperva" in server.lower():
        satpam = "Imperva"; tanda.append("x-iinfo ada")
    if "x-amz-cf-id" in headers or "cloudfront" in server.lower():
        satpam = "AWS CloudFront"; tanda.append("x-amz-cf ada")
    if "x-served-by" in headers and "fastly" in str(headers).lower():
        satpam = "Fastly"; tanda.append("fastly ada")
    if "akamai" in server.lower() or "x-akamai" in str(headers):
        satpam = "Akamai"; tanda.append("akamai ada")
    if headers.get("cf-mitigated"):
        tanda.append("cf-mitigated: " + headers["cf-mitigated"])
    print(f"Domain: {domain}")
    print(f"Status: {status}")
    print(f"Server: {server}")
    print(f"Satpam: {satpam}")
    print("Tanda:", ", ".join(tanda) if tanda else "-")
    input("\nTekan Enter buat balik ke menu...")

def menu134_pemburu_satpam():
    import urllib.request, urllib.error
    print("\n=== 134 PEMBURU SATPAM ===")
    daftar = ["google.com","cloudflare.com","facebook.com","tokopedia.com","shopee.co.id","detik.com","kompas.com"]
    for domain in daftar:
        headers = {}
        status = "?"
        try:
            req = urllib.request.Request("https://"+domain, headers={"User-Agent":"Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120.0 Mobile Safari/537.36"})
            r = urllib.request.urlopen(req, timeout=10)
            status = r.status
            headers = {k.lower():v for k,v in r.headers.items()}
        except urllib.error.HTTPError as e:
            status = e.code
            headers = {k.lower():v for k,v in e.headers.items()}
        except Exception:
            print(f"{domain}: gagal, jaringan putus / kelamaan nunggu")
            continue
        server = headers.get("server","-").lower()
        satpam = "gak ketahuan / gak ada"
        if "cf-ray" in headers or "cloudflare" in server:
            satpam = "Cloudflare"
        elif "x-sucuri-id" in headers or "sucuri" in server:
            satpam = "Sucuri"
        elif "x-iinfo" in headers or "imperva" in server:
            satpam = "Imperva"
        elif "x-amz-cf-id" in headers or "cloudfront" in server:
            satpam = "AWS CloudFront"
        elif "akamai" in server:
            satpam = "Akamai"
        print(f"{domain}: {satpam} ({status})")
    input("\nTekan Enter buat balik ke menu...")

def menu135_contekan():
    import os
    print("\n=== 135 CONTEKAN PERINTAH ===")
    jalan = os.path.expanduser("~/contekan.txt")
    if not os.path.exists(jalan): jalan = "contekan.txt"
    if os.path.exists(jalan):
        print(open(jalan).read())
    else:
        print("File contekan.txt belum ada papai")
    input("Tekan Enter buat balik ke menu...")

def pemburu_subdomain():
    import socket
    print("=== 136 PEMBURU SUBDOMAIN ===")
    domain = input("Domain (contoh google.com): ").strip().replace("https://","").replace("http://","").split("/")[0]
    subs = ["www","mail","api","dev","admin","blog","shop","m","app","portal"]
    hidup = 0
    for s in subs:
        host = f"{s}.{domain}"
        try:
            ip = socket.gethostbyname(host)
            print(f"{host} -> HIDUP {ip}")
            hidup += 1
        except:
            print(f"{host} -> MATI")
    print(f"Total hidup: {hidup}/{len(subs)}")
    input("Tekan Enter buat balik ke menu...")

def pemburu_subdomain_banyak():
    import socket
    print("=== 137 PEMBURU SUBDOMAIN BANYAK ===")
    domains = ["google.com","cloudflare.com","facebook.com","tokopedia.com","shopee.co.id"]
    subs = ["www","mail","api","dev","admin","blog","shop","m","app","portal"]
    hasil = []
    for domain in domains:
        hidup = 0
        for s in subs:
            try:
                socket.gethostbyname(f"{s}.{domain}")
                hidup += 1
            except:
                pass
        print(f"{domain:18} : {hidup}/10 hidup")
        hasil.append((hidup, domain))
    hasil.sort(reverse=True)
    print(f"Pemenang: {hasil[0][1]} ({hasil[0][0]}/10)")
    input("Tekan Enter buat balik ke menu...")

def cek_tls():
    import socket, ssl
    print("=== 138 CEK TLS WEBSITE ===")
    domain = input("Domain (contoh google.com): ").strip().replace("https://","").replace("http://","").split("/")[0]
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((domain,443),timeout=5) as sock:
            with ctx.wrap_socket(sock,server_hostname=domain) as ss:
                print(f"Domain : {domain}")
                print(f"TLS    : {ss.version()}")
                print(f"Cipher : {ss.cipher()[0]}")
                print("Status : AMAN" if ss.version()=="TLSv1.3" else "Status : CUKUP, belum TLS 1.3")
    except Exception as e:
        print(f"Gagal: {e}")
    input("Tekan Enter buat balik ke menu...")

def pemburu_tls_banyak():
    import socket, ssl
    print("=== 139 PEMBURU TLS BANYAK ===")
    domains = ["google.com","cloudflare.com","facebook.com","tokopedia.com","shopee.co.id"]
    aman = 0
    for domain in domains:
        try:
            ctx = ssl.create_default_context()
            with socket.create_connection((domain,443),timeout=5) as sock:
                with ctx.wrap_socket(sock,server_hostname=domain) as ss:
                    v = ss.version()
                    print(f"{domain:18} : {v}")
                    if v == "TLSv1.3":
                        aman += 1
        except Exception as e:
            print(f"{domain:18} : GAGAL")
    print(f"TLS 1.3: {aman}/5 website")
    input("Tekan Enter buat balik ke menu...")

def laporan_modern_final():
    import socket, ssl, urllib.request
    print("=== 140 LAPORAN MODERN FINAL ===")
    domain = input("Domain (contoh google.com): ").strip().replace("https://","").replace("http://","").split("/")[0]
    skor = 0
    try:
        socket.getaddrinfo(domain,443,socket.AF_INET6)
        ipv6 = "ADA"; skor += 1
    except:
        ipv6 = "TIDAK ADA"
    try:
        req = urllib.request.Request(f"https://{domain}",method="HEAD",headers={"User-Agent":"Mozilla/5.0"})
        alt = urllib.request.urlopen(req,timeout=5).headers.get("Alt-Svc","")
        http3 = "ADA" if "h3" in alt else "TIDAK ADA"
        if http3 == "ADA": skor += 1
    except:
        http3 = "TIDAK ADA"
    subs = ["www","mail","api","dev","admin","blog","shop","m","app","portal"]
    hidup = 0
    for s in subs:
        try:
            socket.gethostbyname(f"{s}.{domain}"); hidup += 1
        except: pass
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((domain,443),timeout=5) as sock:
            with ctx.wrap_socket(sock,server_hostname=domain) as ss:
                tls = ss.version()
                if tls == "TLSv1.3": skor += 1
    except:
        tls = "GAGAL"
    print(f"Domain    : {domain}")
    print(f"IPv6      : {ipv6}")
    print(f"HTTP/3    : {http3}")
    print(f"Subdomain : {hidup}/10 hidup")
    print(f"TLS       : {tls}")
    print(f"SKOR MODERN: {skor}/3" + (" SEMPURNA" if skor==3 else ""))
    input("Tekan Enter buat balik ke menu...")

def pemburu_modern_banyak():
    import socket, ssl, urllib.request
    print("=== 141 PEMBURU MODERN BANYAK ===")
    domains = ["google.com","cloudflare.com","facebook.com","tokopedia.com","shopee.co.id"]
    for domain in domains:
        skor = 0
        try:
            socket.getaddrinfo(domain,443,socket.AF_INET6); skor += 1
        except: pass
        try:
            req = urllib.request.Request(f"https://{domain}",method="HEAD",headers={"User-Agent":"Mozilla/5.0"})
            if "h3" in urllib.request.urlopen(req,timeout=5).headers.get("Alt-Svc",""): skor += 1
        except: pass
        try:
            ctx = ssl.create_default_context()
            with socket.create_connection((domain,443),timeout=5) as sock:
                with ctx.wrap_socket(sock,server_hostname=domain) as ss:
                    if ss.version() == "TLSv1.3": skor += 1
        except: pass
        print(f"{domain:18} : {skor}/3" + (" SEMPURNA" if skor==3 else ""))
    input("Tekan Enter buat balik ke menu...")

def cek_kompresi():
    import urllib.request
    print("=== 142 CEK KOMPRESI WEBSITE ===")
    domain = input("Domain (contoh google.com): ").strip().replace("https://","").replace("http://","").split("/")[0]
    try:
        req = urllib.request.Request(f"https://{domain}",headers={"User-Agent":"Mozilla/5.0","Accept-Encoding":"gzip, deflate, br"})
        with urllib.request.urlopen(req,timeout=5) as r:
            enc = r.headers.get("Content-Encoding","tidak ada")
            print(f"Domain   : {domain}")
            print(f"Kompresi : {enc}")
            print("Status   : MODERN (brotli)" if enc=="br" else "Status   : BAGUS (gzip)" if enc=="gzip" else "Status   : BELUM DIKOMPRES")
    except Exception as e:
        print(f"Gagal: {e}")
    input("Tekan Enter buat balik ke menu...")

def pemburu_kompresi_banyak():
    import urllib.request
    print("=== 143 PEMBURU KOMPRESI BANYAK ===")
    domains = ["google.com","cloudflare.com","facebook.com","tokopedia.com","shopee.co.id"]
    for domain in domains:
        try:
            req = urllib.request.Request(f"https://{domain}",headers={"User-Agent":"Mozilla/5.0","Accept-Encoding":"gzip, deflate, br"})
            with urllib.request.urlopen(req,timeout=5) as r:
                enc = r.headers.get("Content-Encoding","tidak ada")
                print(f"{domain:18} : {enc}")
        except:
            print(f"{domain:18} : GAGAL")
    input("Tekan Enter buat balik ke menu...")

def cek_cache():
    import urllib.request
    print("=== 144 CEK CACHE WEBSITE ===")
    domain = input("Domain (contoh cloudflare.com): ").strip().replace("https://","").replace("http://","").split("/")[0]
    try:
        req = urllib.request.Request(f"https://{domain}",headers={"User-Agent":"Mozilla/5.0"})
        with urllib.request.urlopen(req,timeout=5) as r:
            h = r.headers
            print(f"Domain        : {domain}")
            print(f"Cache-Control : {h.get('Cache-Control','tidak ada')}")
            print(f"ETag          : {'ADA' if h.get('ETag') else 'TIDAK ADA'}")
            print(f"CF-Cache      : {h.get('CF-Cache-Status','bukan Cloudflare')}")
            print(f"Age           : {h.get('Age','0')} detik")
    except Exception as e:
        print(f"Gagal: {e}")
    input("Tekan Enter buat balik ke menu...")

def pemburu_cache_banyak():
    import urllib.request
    print("=== 145 PEMBURU CACHE BANYAK ===")
    domains = ["google.com","cloudflare.com","facebook.com","tokopedia.com","shopee.co.id"]
    for domain in domains:
        try:
            req = urllib.request.Request(f"https://{domain}",headers={"User-Agent":"Mozilla/5.0"})
            with urllib.request.urlopen(req,timeout=5) as r:
                cf = r.headers.get("CF-Cache-Status","-")
                cc = r.headers.get("Cache-Control","tidak ada")
                print(f"{domain:18} : CF={cf} | {cc[:30]}")
        except:
            print(f"{domain:18} : GAGAL")
    input("Tekan Enter buat balik ke menu...")

def laporan_kecepatan_final():
    import socket, ssl, urllib.request
    print("=== 146 LAPORAN KECEPATAN FINAL ===")
    domain = input("Domain (contoh cloudflare.com): ").strip().replace("https://","").replace("http://","").split("/")[0]
    skor = 0
    try:
        req = urllib.request.Request(f"https://{domain}",headers={"User-Agent":"Mozilla/5.0","Accept-Encoding":"gzip, deflate, br"})
        with urllib.request.urlopen(req,timeout=5) as r:
            h = r.headers
            http3 = "ADA" if "h3" in h.get("Alt-Svc","") else "TIDAK ADA"
            if http3 == "ADA": skor += 1
            enc = h.get("Content-Encoding","tidak ada")
            if enc in ("br","gzip"): skor += 1
            cache = h.get("CF-Cache-Status", h.get("Cache-Control","tidak ada"))
            if "HIT" in cache or "max-age" in cache: skor += 1
    except:
        http3 = enc = cache = "GAGAL"
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((domain,443),timeout=5) as sock:
            with ctx.wrap_socket(sock,server_hostname=domain) as ss:
                tls = ss.version()
                if tls == "TLSv1.3": skor += 1
    except:
        tls = "GAGAL"
    print(f"Domain   : {domain}")
    print(f"HTTP/3   : {http3}")
    print(f"Kompresi : {enc}")
    print(f"Cache    : {cache}")
    print(f"TLS      : {tls}")
    print(f"SKOR KECEPATAN: {skor}/4" + (" SEMPURNA" if skor==4 else ""))
    input("Tekan Enter buat balik ke menu...")

def pemburu_kecepatan_banyak():
    import socket, ssl, urllib.request
    print("=== 147 PEMBURU KECEPATAN BANYAK ===")
    domains = ["google.com","cloudflare.com","facebook.com","tokopedia.com","shopee.co.id"]
    for domain in domains:
        skor = 0
        try:
            req = urllib.request.Request(f"https://{domain}",headers={"User-Agent":"Mozilla/5.0","Accept-Encoding":"gzip, deflate, br"})
            with urllib.request.urlopen(req,timeout=5) as r:
                h = r.headers
                if "h3" in h.get("Alt-Svc",""): skor += 1
                if h.get("Content-Encoding","") in ("br","gzip"): skor += 1
                cache = h.get("CF-Cache-Status", h.get("Cache-Control",""))
                if "HIT" in cache or "max-age" in cache: skor += 1
        except: pass
        try:
            ctx = ssl.create_default_context()
            with socket.create_connection((domain,443),timeout=5) as sock:
                with ctx.wrap_socket(sock,server_hostname=domain) as ss:
                    if ss.version() == "TLSv1.3": skor += 1
        except: pass
        print(f"{domain:18} : {skor}/4" + (" SEMPURNA" if skor==4 else ""))
    input("Tekan Enter buat balik ke menu...")

def cek_bahasa_website():
    import urllib.request
    print("=== 148 CEK BAHASA WEBSITE ===")
    domain = input("Domain (contoh google.com): ").strip().replace("https://","").replace("http://","").split("/")[0]
    try:
        req = urllib.request.Request(f"https://{domain}",headers={"User-Agent":"Mozilla/5.0"})
        with urllib.request.urlopen(req,timeout=5) as r:
            h = r.headers
            print(f"Domain   : {domain}")
            print(f"Bahasa   : {h.get('Content-Language','tidak disebut')}")
            print(f"Tipe     : {h.get('Content-Type','tidak ada')}")
            print("Charset  : UTF-8 MODERN" if "utf-8" in h.get('Content-Type','').lower() else "Charset  : bukan UTF-8")
    except Exception as e:
        print(f"Gagal: {e}")
    input("Tekan Enter buat balik ke menu...")

def pemburu_bahasa_banyak():
    import urllib.request
    print("=== 149 PEMBURU BAHASA BANYAK ===")
    domains = ["google.com","cloudflare.com","facebook.com","tokopedia.com","shopee.co.id"]
    for domain in domains:
        try:
            req = urllib.request.Request(f"https://{domain}",headers={"User-Agent":"Mozilla/5.0"})
            with urllib.request.urlopen(req,timeout=5) as r:
                tipe = r.headers.get("Content-Type","")
                charset = "UTF-8" if "utf-8" in tipe.lower() else tipe
                print(f"{domain:18} : {charset}")
        except:
            print(f"{domain:18} : GAGAL")
    input("Tekan Enter buat balik ke menu...")

def laporan_sultan_final():
    import socket, ssl, urllib.request
    print("=== 150 LAPORAN SULTAN FINAL ===")
    domain = input("Domain (contoh google.com): ").strip().replace("https://","").replace("http://","").split("/")[0]
    skor = 0; hasil = []
    try:
        socket.getaddrinfo(domain,443,socket.AF_INET6); skor+=1; hasil.append("IPv6        : ADA")
    except: hasil.append("IPv6        : TIDAK ADA")
    try:
        req = urllib.request.Request(f"https://{domain}",headers={"User-Agent":"Mozilla/5.0","Accept-Encoding":"gzip, deflate, br"})
        with urllib.request.urlopen(req,timeout=5) as r:
            h=r.headers
            hasil.append(f"Status      : {r.status}"); skor+=1 if r.status==200 else 0
            http3="ADA" if "h3" in h.get("Alt-Svc","") else "TIDAK ADA"; skor+=1 if http3=="ADA" else 0; hasil.append(f"HTTP/3      : {http3}")
            enc=h.get("Content-Encoding","tidak ada"); skor+=1 if enc in ("br","gzip") else 0; hasil.append(f"Kompresi    : {enc}")
            cache=h.get("CF-Cache-Status",h.get("Cache-Control","tidak ada")); skor+=1 if ("HIT" in cache or "max-age" in cache) else 0; hasil.append(f"Cache       : {cache}")
            utf="UTF-8" if "utf-8" in h.get("Content-Type","").lower() else "bukan UTF-8"; skor+=1 if utf=="UTF-8" else 0; hasil.append(f"Charset     : {utf}")
    except:
        hasil.append("Website     : GAGAL DICEK")
    subs=["www","mail","api","dev","admin","blog","shop","m","app","portal"]; hidup=0
    for s in subs:
        try: socket.gethostbyname(f"{s}.{domain}"); hidup+=1
        except: pass
    skor+=1 if hidup>0 else 0; hasil.append(f"Subdomain   : {hidup}/10 hidup")
    try:
        ctx=ssl.create_default_context()
        with socket.create_connection((domain,443),timeout=5) as sock:
            with ctx.wrap_socket(sock,server_hostname=domain) as ss:
                tls=ss.version(); skor+=1 if tls=="TLSv1.3" else 0; hasil.append(f"TLS         : {tls}")
    except: hasil.append("TLS         : GAGAL")
    print(f"Domain      : {domain}")
    for x in hasil: print(x)
    print(f"SKOR SULTAN : {skor}/8" + (" SEMPURNA" if skor==8 else ""))
    input("Tekan Enter buat balik ke menu...")

def cek_clickjacking():
    import urllib.request
    print("=== 151 CEK CLICKJACKING ===")
    domain = input("Domain (contoh google.com): ").strip()
    url = domain if domain.startswith("http") else "https://" + domain
    try:
        req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
        r = urllib.request.urlopen(req, timeout=15)
        h = {k.lower(): v for k, v in r.headers.items()}
        xfo = h.get("x-frame-options", "")
        csp = h.get("content-security-policy", "")
        print("URL :", r.url)
        print("X-Frame-Options :", xfo or "TIDAK ADA")
        print("CSP frame-ancestors :", "ADA" if "frame-ancestors" in csp else "TIDAK ADA")
        if xfo or "frame-ancestors" in csp:
            print("Hasil: AMAN, website gak bisa di-iframe sembarangan")
        else:
            print("Hasil: RENTAN Clickjacking, bisa di-iframe website lain")
    except Exception as e:
        print("Gagal:", e)

def cek_directory_listing():
    import urllib.request, urllib.error
    print("=== 152 CEK DIRECTORY LISTING ===")
    domain = input("Domain (contoh google.com): ").strip()
    base = domain if domain.startswith("http") else "https://" + domain
    base = base.rstrip("/")
    for path in ["/","/images/","/uploads/","/backup/","/files/","/assets/"]:
        try:
            req = urllib.request.Request(base+path, headers={"User-Agent":"Mozilla/5.0"})
            r = urllib.request.urlopen(req, timeout=10)
            isi = r.read(5000).decode(errors="ignore").lower()
            status = "RENTAN! Directory Listing kebuka" if "index of" in isi else "aman"
            print(path, r.status, status)
        except urllib.error.HTTPError as e:
            print(path, e.code, "aman")
        except Exception as e:
            print(path, "gagal:", e)

def deteksi_waf():
    import urllib.request, urllib.error
    print("=== 153 DETEKSI WAF ===")
    domain = input("Domain (contoh cloudflare.com): ").strip()
    url = domain if domain.startswith("http") else "https://" + domain
    try:
        req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
        r = urllib.request.urlopen(req, timeout=15)
        h = {k.lower(): v.lower() for k, v in r.headers.items()}
        gabung = str(h)
        tanda = [("Cloudflare","cloudflare"),("Akamai","akamai"),("Sucuri","sucuri"),("Incapsula/Imperva","incap"),("AWS WAF/CloudFront","cloudfront"),("Fastly","fastly"),("F5 BIG-IP","bigip"),("ModSecurity","mod_security"),("Wordfence","wordfence")]
        ketemu = [nama for nama, kata in tanda if kata in gabung]
        print("URL :", r.url)
        print("Server :", h.get("server","-"))
        print("WAF/CDN :", ", ".join(ketemu) if ketemu else "Tidak terdeteksi")
        print("CF-Ray :", h.get("cf-ray","-"))
    except urllib.error.HTTPError as e:
        print("Status:", e.code, dict(e.headers).get("Server","-"))
    except Exception as e:
        print("Gagal:", e)

def hash_identifier():
    import re
    print("=== 154 HASH IDENTIFIER ===")
    h = input("Tempel hash: ").strip()
    print("Panjang:", len(h), "karakter")
    if h.startswith("$2a$") or h.startswith("$2b$") or h.startswith("$2y$"):
        print("Jenis: bcrypt (kuat, susah dibongkar)")
    elif h.startswith("$argon2"):
        print("Jenis: Argon2 (paling kuat)")
    elif re.fullmatch(r"[a-fA-F0-9]+", h):
        jenis = {32:"MD5 (lemah!)",40:"SHA1 (lemah)",56:"SHA224",64:"SHA256",96:"SHA384",128:"SHA512"}
        print("Jenis:", jenis.get(len(h), "Hex tidak dikenal"))
    else:
        print("Jenis: bukan hash hex biasa, mungkin Base64 / token")

def cek_mixed_content():
    import urllib.request, re
    print("=== 155 CEK MIXED CONTENT ===")
    domain = input("Domain (contoh google.com): ").strip()
    url = domain if domain.startswith("http") else "https://" + domain
    try:
        req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
        r = urllib.request.urlopen(req, timeout=15)
        isi = r.read(300000).decode(errors="ignore")
        http = sorted(set(re.findall(r'src=["\'](http://[^"\']+)', isi)))
        print("URL :", r.url)
        print("Link HTTP ketemu:", len(http))
        for x in http[:10]:
            print("-", x[:100])
        print("Hasil:", "RENTAN Mixed Content" if http else "AMAN, semua HTTPS")
    except Exception as e:
        print("Gagal:", e)

def pemburu_file_sensitif():
    import urllib.request, urllib.error
    print("=== 156 PEMBURU FILE SENSITIF ===")
    domain = input("Domain (contoh google.com): ").strip()
    base = domain if domain.startswith("http") else "https://" + domain
    base = base.rstrip("/")
    for path in ["/.env","/.git/config","/backup.zip","/database.sql","/wp-config.php.bak","/.DS_Store","/phpinfo.php"]:
        try:
            req = urllib.request.Request(base+path, method="HEAD", headers={"User-Agent":"Mozilla/5.0"})
            r = urllib.request.urlopen(req, timeout=10)
            print(path, r.status, "KEBUKA! Perlu dicek" if r.status == 200 else "aman")
        except urllib.error.HTTPError as e:
            print(path, e.code, "aman")
        except Exception as e:
            print(path, "gagal:", e)

def cek_open_redirect():
    import urllib.request, urllib.error
    print("=== 157 CEK OPEN REDIRECT ===")
    domain = input("Domain (contoh google.com): ").strip()
    base = domain if domain.startswith("http") else "https://" + domain
    base = base.rstrip("/")
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None
    opener = urllib.request.build_opener(NoRedirect)
    for param in ["next","url","redirect","return","continue"]:
        url = f"{base}/?{param}=https://example.com"
        try:
            r = opener.open(url, timeout=10)
            print(param, r.status, "aman")
        except urllib.error.HTTPError as e:
            loc = e.headers.get("Location","")
            print(param, e.code, "RENTAN -> "+loc if loc.startswith("https://example.com") else "aman")
        except Exception as e:
            print(param, "gagal:", e)

def cek_reflected_xss():
    import urllib.request, urllib.parse
    print("=== 158 CEK REFLECTED XSS AMAN ===")
    domain = input("Domain (contoh google.com): ").strip()
    base = domain if domain.startswith("http") else "https://" + domain
    base = base.rstrip("/")
    penanda = "indra<test>12345"
    for param in ["q","search","query","keyword","name"]:
        url = f"{base}/?{param}=" + urllib.parse.quote(penanda)
        try:
            req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
            isi = urllib.request.urlopen(req, timeout=10).read(200000).decode(errors="ignore")
            if penanda in isi:
                print(param, "RENTAN, penanda balik tanpa disaring")
            elif "indra" in isi:
                print(param, "balik tapi disaring, aman")
            else:
                print(param, "tidak balik, aman")
        except Exception as e:
            print(param, "gagal:", e)

def pemburu_parameter():
    import urllib.request, re
    from urllib.parse import urlparse, parse_qs
    print("=== 159 PEMBURU PARAMETER URL ===")
    domain = input("Domain (contoh detik.com): ").strip()
    url = domain if domain.startswith("http") else "https://" + domain
    try:
        req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
        isi = urllib.request.urlopen(req, timeout=15).read(300000).decode(errors="ignore")
        links = sorted(set(re.findall(r'href=["\']([^"\']*\?[^"\']+)', isi)))
        print("Link berparameter ketemu:", len(links))
        for x in links[:15]:
            print("-", x[:110])
        params = sorted(set(k for x in links for k in parse_qs(urlparse(x).query)))
        print("Nama parameter:", ", ".join(params) if params else "-")
    except Exception as e:
        print("Gagal:", e)

def laporan_cyber_final():
    import urllib.request, urllib.error, re
    print("=== 160 LAPORAN CYBER SECURITY FINAL ===")
    domain = input("Domain (contoh google.com): ").strip()
    base = domain if domain.startswith("http") else "https://" + domain
    base = base.rstrip("/")
    skor = 0
    try:
        req = urllib.request.Request(base, headers={"User-Agent":"Mozilla/5.0"})
        r = urllib.request.urlopen(req, timeout=15)
        h = {k.lower(): v for k, v in r.headers.items()}
        isi = r.read(300000).decode(errors="ignore")
        print("URL :", r.url)
        aman = bool(h.get("x-frame-options") or "frame-ancestors" in h.get("content-security-policy",""))
        print("Clickjacking :", "AMAN" if aman else "RENTAN"); skor += aman
        print("Server/WAF :", h.get("server","-")); skor += bool(h.get("server"))
        mixed = re.findall(r'src=["\']http://', isi)
        print("Mixed Content:", "AMAN" if not mixed else "RENTAN"); skor += not mixed
        params = sorted(set(re.findall(r'[?&]([a-zA-Z_]+)=', isi)))
        print("Parameter    :", ", ".join(params[:10]) or "-")
    except Exception as e:
        print("Gagal utama:", e)
    bocor = 0
    for path in ["/.env","/.git/config","/backup.zip","/phpinfo.php"]:
        try:
            req = urllib.request.Request(base+path, method="HEAD", headers={"User-Agent":"Mozilla/5.0"})
            if urllib.request.urlopen(req, timeout=8).status == 200: bocor += 1
        except Exception:
            pass
    print("File Sensitif:", "AMAN" if bocor == 0 else f"{bocor} KEBUKA"); skor += bocor == 0
    print(f"\nSKOR CYBER SECURITY: {skor}/4")

def cek_cors_lanjutan():
    import urllib.request
    print("=== 161 CEK CORS LANJUTAN ===")
    domain = input("Domain (contoh google.com): ").strip().replace("https://","").replace("http://","").split("/")[0]
    req = urllib.request.Request("https://"+domain, headers={"User-Agent":"Mozilla/5.0","Origin":"https://evil.com"})
    try:
        r = urllib.request.urlopen(req, timeout=10)
        acao = r.headers.get("Access-Control-Allow-Origin","-")
        acac = r.headers.get("Access-Control-Allow-Credentials","-")
        print("Domain :", domain)
        print("Allow-Origin :", acao)
        print("Allow-Credentials :", acac)
        if acao == "https://evil.com" and acac.lower() == "true":
            print("Hasil : BAHAYA! Origin jahat diizinkan + credentials")
        elif acao == "*":
            print("Hasil : WASPADA, semua website diizinkan (*)")
        elif acao == "https://evil.com":
            print("Hasil : WASPADA, Origin dipantulkan")
        else:
            print("Hasil : AMAN, Origin jahat tidak diizinkan")
    except Exception as e:
        print("Gagal:", e)

def pemburu_cors_banyak():
    import urllib.request
    print("=== 162 PEMBURU CORS BANYAK ===")
    print("Contoh: google.com,github.com,youtube.com")
    data = input("Domain pisah koma: ").strip()
    domains = [d.strip().replace("https://","").replace("http://","").split("/")[0] for d in data.split(",") if d.strip()]
    bahaya = 0
    for domain in domains:
        req = urllib.request.Request("https://"+domain, headers={"User-Agent":"Mozilla/5.0","Origin":"https://evil.com"})
        try:
            r = urllib.request.urlopen(req, timeout=10)
            acao = r.headers.get("Access-Control-Allow-Origin","-")
            acac = r.headers.get("Access-Control-Allow-Credentials","-")
            if acao == "https://evil.com" and acac.lower() == "true":
                hasil = "BAHAYA"; bahaya += 1
            elif acao in ("*","https://evil.com"):
                hasil = "WASPADA"
            else:
                hasil = "AMAN"
            print(domain, "=>", hasil, "| Origin:", acao)
        except Exception as e:
            print(domain, "=> GAGAL:", e)
    print("Total dicek:", len(domains), "| BAHAYA:", bahaya)

def cek_host_header():
    import socket, ssl
    print("=== 163 CEK HOST HEADER INJECTION ===")
    domain = input("Domain (contoh google.com): ").strip().replace("https://","").replace("http://","").split("/")[0]
    try:
        ctx = ssl.create_default_context()
        s = ctx.wrap_socket(socket.create_connection((domain,443),timeout=10), server_hostname=domain)
        req = f"GET / HTTP/1.1\r\nHost: evil.com\r\nUser-Agent: Mozilla/5.0\r\nConnection: close\r\n\r\n"
        s.sendall(req.encode())
        data = s.recv(8192).decode(errors="ignore")
        s.close()
        status = data.splitlines()[0] if data else "-"
        print("Domain :", domain)
        print("Host palsu : evil.com")
        print("Status :", status)
        if "evil.com" in data.lower():
            print("Hasil : WASPADA, evil.com muncul di balasan website")
            for line in data.splitlines():
                if "evil.com" in line.lower():
                    print("Bukti :", line.strip())
        else:
            print("Hasil : AMAN, website tidak ketipu Host palsu")
    except Exception as e:
        print("Gagal:", e)

def pemburu_host_header_banyak():
    import socket, ssl
    print("=== 164 PEMBURU HOST HEADER BANYAK ===")
    print("Contoh: google.com,youtube.com,github.com")
    data = input("Domain pisah koma: ").strip()
    domains = [d.strip().replace("https://","").replace("http://","").split("/")[0] for d in data.split(",") if d.strip()]
    waspada = 0
    for domain in domains:
        try:
            ctx = ssl.create_default_context()
            s = ctx.wrap_socket(socket.create_connection((domain,443),timeout=10), server_hostname=domain)
            req = "GET / HTTP/1.1\r\nHost: evil.com\r\nUser-Agent: Mozilla/5.0\r\nConnection: close\r\n\r\n"
            s.sendall(req.encode())
            balas = s.recv(8192).decode(errors="ignore")
            s.close()
            status = balas.splitlines()[0] if balas else "-"
            if "evil.com" in balas.lower():
                hasil = "WASPADA"; waspada += 1
            else:
                hasil = "AMAN"
            print(domain, "=>", hasil, "|", status)
        except Exception as e:
            print(domain, "=> GAGAL:", e)
    print("Total dicek:", len(domains), "| WASPADA:", waspada)

def cek_crlf():
    import socket, ssl
    print("=== 165 CEK CRLF INJECTION ===")
    domain = input("Domain (contoh google.com): ").strip().replace("https://","").replace("http://","").split("/")[0]
    try:
        ctx = ssl.create_default_context()
        s = ctx.wrap_socket(socket.create_connection((domain,443),timeout=10), server_hostname=domain)
        path = "/%0d%0aSet-Cookie:%20indra=123"
        req = f"GET {path} HTTP/1.1\r\nHost: {domain}\r\nUser-Agent: Mozilla/5.0\r\nConnection: close\r\n\r\n"
        s.sendall(req.encode())
        data = s.recv(8192).decode(errors="ignore")
        s.close()
        status = data.splitlines()[0] if data else "-"
        print("Domain :", domain)
        print("Status :", status)
        kepala = data.split("\r\n\r\n")[0].lower()
        if "set-cookie: indra=123" in kepala:
            print("Hasil : BAHAYA, cookie palsu indra=123 muncul di header")
        else:
            print("Hasil : AMAN, website tidak ketipu baris palsu")
    except Exception as e:
        print("Gagal:", e)

def pemburu_crlf_banyak():
    import socket, ssl
    print("=== 166 PEMBURU CRLF BANYAK ===")
    print("Contoh: google.com,youtube.com,wikipedia.org")
    data = input("Domain pisah koma: ").strip()
    domains = [d.strip().replace("https://","").replace("http://","").split("/")[0] for d in data.split(",") if d.strip()]
    bahaya = 0
    for domain in domains:
        try:
            ctx = ssl.create_default_context()
            s = ctx.wrap_socket(socket.create_connection((domain,443),timeout=10), server_hostname=domain)
            path = "/%0d%0aSet-Cookie:%20indra=123"
            req = f"GET {path} HTTP/1.1\r\nHost: {domain}\r\nUser-Agent: Mozilla/5.0\r\nConnection: close\r\n\r\n"
            s.sendall(req.encode())
            balas = s.recv(8192).decode(errors="ignore")
            s.close()
            status = balas.splitlines()[0] if balas else "-"
            kepala = balas.split("\r\n\r\n")[0].lower()
            if "set-cookie: indra=123" in kepala:
                hasil = "BAHAYA"; bahaya += 1
            else:
                hasil = "AMAN"
            print(domain, "=>", hasil, "|", status)
        except Exception as e:
            print(domain, "=> GAGAL:", e)
    print("Total dicek:", len(domains), "| BAHAYA:", bahaya)

def laporan_injection_final():
    import socket, ssl, urllib.request
    print("=== 167 LAPORAN INJECTION FINAL ===")
    domain = input("Domain (contoh google.com): ").strip().replace("https://","").replace("http://","").split("/")[0]
    skor = 0
    # 1 CORS
    try:
        req = urllib.request.Request("https://"+domain, headers={"User-Agent":"Mozilla/5.0","Origin":"https://evil.com"})
        r = urllib.request.urlopen(req, timeout=10)
        acao = r.headers.get("Access-Control-Allow-Origin","-")
        acac = r.headers.get("Access-Control-Allow-Credentials","-")
        if acao == "https://evil.com" and acac.lower() == "true":
            print("[CORS] BAHAYA"); skor += 1
        elif acao in ("*","https://evil.com"):
            print("[CORS] WASPADA")
        else:
            print("[CORS] AMAN")
    except Exception as e:
        print("[CORS] GAGAL:", e)
    # 2 Host Header + 3 CRLF
    for nama, path, host in [("HOST","/","evil.com"),("CRLF","/%0d%0aSet-Cookie:%20indra=123",domain)]:
        try:
            ctx = ssl.create_default_context()
            s = ctx.wrap_socket(socket.create_connection((domain,443),timeout=10), server_hostname=domain)
            req = f"GET {path} HTTP/1.1\r\nHost: {host}\r\nUser-Agent: Mozilla/5.0\r\nConnection: close\r\n\r\n"
            s.sendall(req.encode())
            data = s.recv(8192).decode(errors="ignore")
            s.close()
            if nama == "HOST" and "evil.com" in data.lower():
                print("[HOST] WASPADA"); skor += 1
            elif nama == "CRLF" and "set-cookie: indra=123" in data.split("\r\n\r\n")[0].lower():
                print("[CRLF] BAHAYA"); skor += 1
            else:
                print(f"[{nama}] AMAN")
        except Exception as e:
            print(f"[{nama}] GAGAL:", e)
    print("Domain :", domain)
    print("Total celah ketemu :", skor)
    print("Kesimpulan :", "AMAN" if skor == 0 else "ADA CELAH, PERLU DICEK")

def cek_sqli():
    import urllib.request, urllib.parse
    print("=== 168 CEK SQL INJECTION ===")
    url = input("URL ada parameter (contoh https://site.com/?id=1): ").strip()
    if "?" not in url:
        print("Harus ada ?parameter= ya papai")
        return
    tanda = ["sql syntax","mysql","postgresql","sqlite","ora-","syntax error","unclosed quotation","odbc"]
    def ambil(u):
        try:
            req = urllib.request.Request(u, headers={"User-Agent":"Mozilla/5.0"})
            return urllib.request.urlopen(req, timeout=10).read().decode(errors="ignore").lower()
        except Exception as e:
            try:
                return e.read().decode(errors="ignore").lower()
            except:
                return ""
    asli = ambil(url)
    suntik = ambil(url + "'")
    print("URL :", url)
    ketemu = [t for t in tanda if t in suntik and t not in asli]
    if ketemu:
        print("HASIL : MUNGKIN SQLi! Error muncul:", ", ".join(ketemu))
    elif len(suntik) != len(asli):
        print("HASIL : Waspada, isi halaman berubah setelah dikasih tanda '")
        print("Panjang asli:", len(asli), "| Panjang suntik:", len(suntik))
    else:
        print("HASIL : Tidak ada tanda SQLi error")

def pemburu_sqli_banyak():
    import urllib.parse
    print("=== 169 PEMBURU PARAMETER BERISIKO ===")
    print("Buat audit website papai sendiri ya")
    data = input("URL pisah koma (contoh https://site.com/?id=1,https://site.com/?q=tes): ").strip()
    urls = [u.strip() for u in data.split(",") if u.strip()]
    if not urls:
        print("URL kosong papai")
        return
    for i, url in enumerate(urls, 1):
        p = urllib.parse.urlparse(url)
        param = urllib.parse.parse_qs(p.query)
        print(f"\n[{i}] {url}")
        print("HTTPS :", "YA aman" if p.scheme == "https" else "BELUM, waspada")
        print("Parameter :", ", ".join(param.keys()) if param else "tidak ada")
        print("Jumlah parameter :", len(param))
        if param:
            print("Saran : di server pakai prepared statement, jangan gabung input langsung ke query SQL")
        else:
            print("Hasil : tidak ada parameter, risiko dari URL kecil")
    print("\nSelesai papai, total dicek:", len(urls))

def laporan_parameter_final():
    import urllib.parse
    print("=== 170 LAPORAN PARAMETER FINAL ===")
    url = input("URL website papai sendiri: ").strip()
    p = urllib.parse.urlparse(url)
    param = urllib.parse.parse_qs(p.query)
    skor = 100
    print("\nURL :", url)
    if p.scheme == "https":
        print("[OK] HTTPS aktif")
    else:
        print("[!] Belum HTTPS"); skor -= 30
    if param:
        print("[!] Ada parameter:", ", ".join(param.keys())); skor -= 10
        print("    Pastikan server pakai prepared statement")
    else:
        print("[OK] Tidak ada parameter di URL")
    if len(url) > 200:
        print("[!] URL kepanjangan"); skor -= 10
    else:
        print("[OK] Panjang URL wajar")
    print("\nSKOR KEAMANAN PARAMETER :", max(skor,0), "/ 100")
    print("Checklist papai:")
    print("1. Prepared statement di semua query")
    print("2. Validasi input, tolak karakter aneh")
    print("3. Error database jangan ditampilkan ke pengunjung")
    print("4. Update CMS/plugin rutin")

def cek_jwt():
    import base64, json, time
    print("=== 171 CEK JWT TOKEN ===")
    print("Tempel token JWT papai sendiri ya")
    token = input("Token: ").strip()
    bagian = token.split(".")
    if len(bagian) != 3:
        print("Bukan JWT papai, JWT itu 3 bagian dipisah titik")
        return
    def bongkar(s):
        s += "=" * (-len(s) % 4)
        return json.loads(base64.urlsafe_b64decode(s))
    try:
        header = bongkar(bagian[0])
        isi = bongkar(bagian[1])
    except Exception as e:
        print("Gagal bongkar token:", e)
        return
    print("\nHEADER :", header)
    print("ISI    :", isi)
    print("Algoritma :", header.get("alg","?"))
    if header.get("alg") == "none":
        print("[!] BAHAYA alg none, token bisa dipalsukan")
    if "exp" in isi:
        sisa = int(isi["exp"] - time.time())
        print("Kadaluarsa :", "sudah lewat" if sisa < 0 else f"{sisa} detik lagi")
    else:
        print("[!] Tidak ada exp, token tidak kadaluarsa")
    print("\nCatatan: ini cuma membaca isi, tanda tangan token tidak dicek di sini")

def bikin_jwt():
    import base64, json, time, hmac, hashlib
    print("=== 172 BIKIN JWT LATIHAN ===")
    nama = input("Nama: ").strip() or "Indra"
    rahasia = input("Kata rahasia server: ").strip() or "rahasia-papai"
    def e(d):
        return base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip("=")
    header = e({"alg":"HS256","typ":"JWT"})
    isi = e({"name":nama,"iat":int(time.time()),"exp":int(time.time())+3600})
    pesan = header + "." + isi
    tanda = base64.urlsafe_b64encode(hmac.new(rahasia.encode(), pesan.encode(), hashlib.sha256).digest()).decode().rstrip("=")
    token = pesan + "." + tanda
    print("\nToken JWT papai:")
    print(token)
    print("\nBerlaku 1 jam. Coba cek token ini pakai menu 171 ya")
    print("Ingat: kata rahasia jangan dibagikan, itu kunci servernya")

def verifikasi_jwt():
    import base64, json, time, hmac, hashlib
    print("=== 173 VERIFIKASI JWT ===")
    token = input("Token: ").strip()
    rahasia = input("Kata rahasia server: ").strip()
    bagian = token.split(".")
    if len(bagian) != 3:
        print("Bukan JWT papai, harus 3 bagian")
        return
    pesan = bagian[0] + "." + bagian[1]
    tanda_asli = base64.urlsafe_b64encode(hmac.new(rahasia.encode(), pesan.encode(), hashlib.sha256).digest()).decode().rstrip("=")
    if hmac.compare_digest(tanda_asli, bagian[2]):
        print("\nHASIL : ASLI, tanda tangan cocok")
    else:
        print("\nHASIL : PALSU / kata rahasia salah, tanda tangan tidak cocok")
        return
    s = bagian[1] + "=" * (-len(bagian[1]) % 4)
    isi = json.loads(base64.urlsafe_b64decode(s))
    print("Isi token :", isi)
    if "exp" in isi and isi["exp"] < time.time():
        print("[!] Token sudah kadaluarsa")
    else:
        print("[OK] Token masih berlaku")

def laporan_jwt_final():
    import base64, json, time
    print("=== 174 LAPORAN JWT FINAL ===")
    token = input("Token JWT papai sendiri: ").strip()
    bagian = token.split(".")
    if len(bagian) != 3:
        print("Bukan JWT papai")
        return
    def bongkar(s):
        return json.loads(base64.urlsafe_b64decode(s + "=" * (-len(s) % 4)))
    try:
        header, isi = bongkar(bagian[0]), bongkar(bagian[1])
    except Exception as e:
        print("Gagal bongkar:", e)
        return
    skor = 100
    print("\nHeader :", header)
    print("Isi    :", isi)
    if header.get("alg") in ("HS256","RS256","ES256"):
        print("[OK] Algoritma kuat:", header.get("alg"))
    else:
        print("[!] Algoritma lemah/aneh:", header.get("alg")); skor -= 40
    if "exp" in isi and isi["exp"] > time.time():
        print("[OK] Ada exp dan masih berlaku")
    else:
        print("[!] exp tidak ada / sudah lewat"); skor -= 30
    bocor = [k for k in isi if k.lower() in ("password","sandi","secret","pin")]
    if bocor:
        print("[!] Data rahasia di token:", bocor); skor -= 30
    else:
        print("[OK] Tidak ada password/secret di isi token")
    print("\nSKOR JWT :", max(skor,0), "/ 100")
    print("Ingat papai: isi JWT bisa dibaca siapa aja, jangan taruh rahasia di dalamnya")

def cek_api():
    import urllib.request, json
    print("=== 175 CEK KEAMANAN API ===")
    url = input("URL API papai sendiri: ").strip()
    if not url.startswith("http"):
        url = "https://" + url
    try:
        req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0","Accept":"application/json"})
        r = urllib.request.urlopen(req, timeout=10)
        isi = r.read().decode(errors="ignore")
        head = dict(r.headers)
        kode = r.status
    except Exception as e:
        print("Gagal buka API:", e)
        return
    skor = 100
    print("\nURL :", url)
    print("Status :", kode)
    if url.startswith("https://"):
        print("[OK] HTTPS aktif")
    else:
        print("[!] Belum HTTPS"); skor -= 30
    tipe = head.get("Content-Type","")
    print("Content-Type :", tipe or "-")
    if "json" in tipe:
        print("[OK] Jawaban JSON")
    else:
        print("[!] Bukan JSON"); skor -= 10
    for h in ["Strict-Transport-Security","X-Content-Type-Options","Cache-Control"]:
        if h in head:
            print("[OK] Ada header", h)
        else:
            print("[!] Tidak ada header", h); skor -= 10
    if "Server" in head:
        print("[!] Server bocor:", head["Server"]); skor -= 10
    try:
        json.loads(isi)
        print("[OK] Isi JSON valid, panjang", len(isi))
    except:
        print("[!] Isi bukan JSON valid")
    print("\nSKOR API :", max(skor,0), "/ 100")

def pemburu_api():
    import urllib.request, urllib.error
    print("=== 176 PEMBURU API BANYAK ===")
    teks = input("URL API papai, pisah koma: ").strip()
    urls = [u.strip() for u in teks.replace(" ", ",").split(",") if u.strip()]
    if not urls:
        print("[!] Belum ada URL papai")
        return
    hasil = []
    for url in urls:
        if not url.startswith("http"):
            url = "https://" + url
        skor = 0
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "INDRA-TOOL/176"})
            with urllib.request.urlopen(req, timeout=8) as r:
                status = r.status
                ctype = r.headers.get("Content-Type", "-")
                xcto = r.headers.get("X-Content-Type-Options")
            if url.startswith("https://"): skor += 25
            if status == 200: skor += 25
            if "json" in ctype.lower(): skor += 25
            if xcto: skor += 25
            print(f"\n{url}")
            print(f"Status : {status}")
            print(f"Content-Type : {ctype}")
            print("[OK] Ada X-Content-Type-Options" if xcto else "[!] Tidak ada header X-Content-Type-Options")
            print(f"SKOR API : {skor} / 100")
        except Exception as e:
            print(f"\n{url}")
            print(f"Gagal buka API: {e}")
            print("SKOR API : 0 / 100")
            skor = 0
        hasil.append((skor, url))
    hasil.sort(reverse=True)
    rata = sum(s for s, u in hasil) // len(hasil)
    print("\n=== HASIL PEMBURU API ===")
    for skor, url in hasil:
        print(f"{skor}/100  {url}")
    print(f"RATA-RATA SKOR : {rata} / 100")
    print(f"TERBAIK : {hasil[0][1]} ({hasil[0][0]}/100)")

def laporan_api():
    import urllib.request
    print("=== 177 LAPORAN API FINAL ===")
    url = input("URL API papai sendiri: ").strip()
    if not url.startswith("http"):
        url = "https://" + url
    skor = 0
    saran = []
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "INDRA-TOOL/177"})
        with urllib.request.urlopen(req, timeout=8) as r:
            status = r.status
            h = r.headers
        ctype = h.get("Content-Type", "-")
        print(f"\nURL : {url}")
        print(f"Status : {status}")
        print(f"Content-Type : {ctype}")
        if url.startswith("https://"):
            skor += 20; print("[OK] HTTPS aktif (+20)")
        else:
            print("[!] Masih HTTP"); saran.append("Pindah ke HTTPS")
        if status == 200:
            skor += 20; print("[OK] Status 200 (+20)")
        else:
            print(f"[!] Status bukan 200"); saran.append("Cek kenapa status bukan 200")
        if "json" in ctype.lower():
            skor += 20; print("[OK] Format JSON (+20)")
        else:
            print("[!] Bukan JSON"); saran.append("API sebaiknya balas JSON")
        if h.get("X-Content-Type-Options"):
            skor += 15; print("[OK] X-Content-Type-Options ada (+15)")
        else:
            print("[!] Tidak ada X-Content-Type-Options"); saran.append("Tambah header X-Content-Type-Options: nosniff")
        if h.get("Strict-Transport-Security"):
            skor += 15; print("[OK] HSTS ada (+15)")
        else:
            print("[!] Tidak ada HSTS"); saran.append("Tambah header Strict-Transport-Security")
        cors = h.get("Access-Control-Allow-Origin", "")
        if cors == "*":
            print("[!] CORS terbuka untuk semua (*)"); saran.append("Batasi CORS, jangan pakai *")
        else:
            skor += 10; print("[OK] CORS tidak terbuka bebas (+10)")
        server = h.get("Server")
        if server:
            print(f"[!] Server bocor info: {server}"); saran.append("Sembunyikan header Server")
        print(f"\nSKOR API FINAL : {skor} / 100")
        vonis = "AMAN" if skor >= 80 else "LUMAYAN" if skor >= 50 else "BERISIKO"
        print(f"VONIS : {vonis}")
        if saran:
            print("\nSARAN PERBAIKAN:")
            for i, x in enumerate(saran, 1):
                print(f"{i}. {x}")
        else:
            print("\nTidak ada saran, API papai udah rapi.")
    except Exception as e:
        print(f"Gagal buka API: {e}")

def cek_rate_limit():
    import urllib.request, urllib.error, datetime
    print("=== 178 CEK RATE LIMIT API ===")
    url = input("URL API papai sendiri: ").strip()
    if not url.startswith("http"):
        url = "https://" + url
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "INDRA-TOOL/178"})
        try:
            with urllib.request.urlopen(req, timeout=8) as r:
                status = r.status
                h = r.headers
        except urllib.error.HTTPError as e:
            status = e.code
            h = e.headers
        print(f"\nURL : {url}")
        print(f"Status : {status}")
        if status == 429:
            print("[!] KENA RATE LIMIT, kebanyakan request papai")
        nama = ["X-RateLimit-Limit","X-RateLimit-Remaining","X-RateLimit-Reset","RateLimit-Limit","RateLimit-Remaining","RateLimit-Reset","Retry-After","X-Rate-Limit-Limit","X-Rate-Limit-Remaining"]
        ketemu = 0
        for n in nama:
            v = h.get(n)
            if v:
                ketemu += 1
                print(f"[OK] {n} : {v}")
                if "Reset" in n and v.isdigit() and len(v) >= 10:
                    waktu = datetime.datetime.fromtimestamp(int(v)).strftime("%d-%m-%Y %H:%M:%S")
                    print(f"     Reset jam : {waktu}")
        if ketemu == 0:
            print("[!] Tidak ada header rate limit")
            print("Artinya API ini enggak ngasih tau batasnya, atau memang enggak dibatasi.")
            print("SKOR RATE LIMIT : 0 / 100")
        else:
            skor = min(100, ketemu * 34)
            print(f"\nHeader rate limit ketemu : {ketemu}")
            print(f"SKOR RATE LIMIT : {skor} / 100")
            print("VONIS : TERLINDUNGI" if ketemu >= 2 else "VONIS : LUMAYAN")
    except Exception as e:
        print(f"Gagal buka API: {e}")

def pemburu_rate_limit():
    import urllib.request, urllib.error
    print("=== 179 PEMBURU RATE LIMIT BANYAK ===")
    teks = input("URL API papai, pisah koma: ").strip()
    urls = [u.strip() for u in teks.replace(" ", ",").split(",") if u.strip()]
    if not urls:
        print("[!] Belum ada URL papai")
        return
    hasil = []
    nama = ["X-RateLimit-Limit","X-RateLimit-Remaining","X-RateLimit-Reset","RateLimit-Limit","RateLimit-Remaining","RateLimit-Reset","Retry-After"]
    for url in urls:
        if not url.startswith("http"):
            url = "https://" + url
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "INDRA-TOOL/179"})
            try:
                with urllib.request.urlopen(req, timeout=8) as r:
                    status = r.status
                    h = r.headers
            except urllib.error.HTTPError as e:
                status = e.code
                h = e.headers
            ketemu = sum(1 for n in nama if h.get(n))
            limit = h.get("X-RateLimit-Limit") or h.get("RateLimit-Limit") or "-"
            sisa = h.get("X-RateLimit-Remaining") or h.get("RateLimit-Remaining") or "-"
            skor = min(100, ketemu * 34)
            print(f"\n{url}")
            print(f"Status : {status}")
            print(f"Limit : {limit} | Sisa : {sisa}")
            print(f"SKOR RATE LIMIT : {skor} / 100")
        except Exception as e:
            print(f"\n{url}")
            print(f"Gagal buka API: {e}")
            print("SKOR RATE LIMIT : 0 / 100")
            skor = 0
        hasil.append((skor, url))
    hasil.sort(reverse=True)
    rata = sum(s for s, u in hasil) // len(hasil)
    print("\n=== HASIL PEMBURU RATE LIMIT ===")
    for skor, url in hasil:
        print(f"{skor}/100  {url}")
    print(f"RATA-RATA SKOR : {rata} / 100")
    print(f"TERBAIK : {hasil[0][1]} ({hasil[0][0]}/100)")
    print(f"PALING BOLONG : {hasil[-1][1]} ({hasil[-1][0]}/100)")

def laporan_rate_limit():
    import urllib.request, urllib.error, datetime
    print("=== 180 LAPORAN RATE LIMIT FINAL ===")
    url = input("URL API papai sendiri: ").strip()
    if not url.startswith("http"):
        url = "https://" + url
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "INDRA-TOOL/180"})
        try:
            with urllib.request.urlopen(req, timeout=8) as r:
                status = r.status
                h = r.headers
        except urllib.error.HTTPError as e:
            status = e.code
            h = e.headers
        limit = h.get("X-RateLimit-Limit") or h.get("RateLimit-Limit")
        sisa = h.get("X-RateLimit-Remaining") or h.get("RateLimit-Remaining")
        reset = h.get("X-RateLimit-Reset") or h.get("RateLimit-Reset")
        print(f"\nURL : {url}")
        print(f"Status : {status}")
        skor = 0
        saran = []
        if limit:
            skor += 40; print(f"[OK] Limit ada : {limit} (+40)")
        else:
            print("[!] Tidak ada limit"); saran.append("Pasang rate limit di API")
        if sisa:
            skor += 30; print(f"[OK] Sisa kuota : {sisa} (+30)")
            if limit and limit.isdigit() and sisa.isdigit() and int(limit) > 0:
                persen = int(sisa) * 100 // int(limit)
                print(f"Sisa persen : {persen}%")
                if persen <= 10:
                    print("[!] Kuota hampir habis papai, pelan-pelan")
        else:
            print("[!] Tidak ada info sisa"); saran.append("Tampilkan header sisa kuota")
        if reset:
            skor += 30; print(f"[OK] Reset ada : {reset} (+30)")
            if reset.isdigit() and len(reset) >= 10:
                waktu = datetime.datetime.fromtimestamp(int(reset)).strftime("%d-%m-%Y %H:%M:%S")
                print(f"Reset jam : {waktu}")
        else:
            print("[!] Tidak ada info reset"); saran.append("Tampilkan header waktu reset")
        if status == 429:
            print("[!] Lagi kena rate limit sekarang")
        print(f"\nSKOR RATE LIMIT FINAL : {skor} / 100")
        vonis = "AMAN" if skor >= 80 else "RAWAN" if skor >= 40 else "BOLONG"
        print(f"VONIS : {vonis}")
        if saran:
            print("\nSARAN PERBAIKAN:")
            for i, x in enumerate(saran, 1):
                print(f"{i}. {x}")
        else:
            print("\nTidak ada saran, rate limit papai udah rapi.")
    except Exception as e:
        print(f"Gagal buka API: {e}")

def cek_api_key_bocor():
    import urllib.parse, re
    print("=== 181 CEK API KEY BOCOR DI URL ===")
    url = input("URL papai sendiri: ").strip()
    if not url.startswith("http"):
        url = "https://" + url
    bahaya = ["api_key","apikey","api-key","key","token","access_token","auth","secret","password","passwd","private_key"]
    q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
    skor = 100
    ketemu = []
    for k, v in q.items():
        if k.lower() in bahaya:
            ketemu.append(k)
            skor -= 25
            print(f"[BAHAYA] Parameter bocor: {k} = {v[0][:4]}****")
        else:
            print(f"[OK] Parameter aman: {k}")
    if re.search(r"(sk-|ghp_|AIza|AKIA)[A-Za-z0-9_\-]{10,}", url):
        print("[BAHAYA] Pola API key asli ketemu di URL!")
        skor -= 40
    if not q:
        print("[OK] Enggak ada parameter di URL")
    if not ketemu and skor == 100:
        print("[OK] Enggak ada API key bocor")
    skor = max(0, skor)
    print(f"SKOR: {skor}/100")
    print("Saran: API key taruh di header Authorization, jangan di URL ya papai")

def pemburu_api_key_banyak():
    import urllib.parse, re
    print("=== 182 PEMBURU API KEY BANYAK ===")
    print("Pisah pakai koma ya papai")
    data = input("URL papai sendiri: ").strip()
    urls = [u.strip() for u in data.split(",") if u.strip()]
    bahaya = ["api_key","apikey","api-key","key","token","access_token","auth","secret","password","passwd","private_key"]
    bocor = 0
    for url in urls:
        if not url.startswith("http"):
            url = "https://" + url
        q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        ketemu = [k for k in q if k.lower() in bahaya]
        pola = bool(re.search(r"(sk-|ghp_|AIza|AKIA)[A-Za-z0-9_\-]{10,}", url))
        if ketemu or pola:
            bocor += 1
            print(f"[BAHAYA] {url} -> {', '.join(ketemu) if ketemu else 'pola API key'}")
        else:
            print(f"[OK] {url}")
    print(f"Total: {len(urls)} URL | Bocor: {bocor} | Aman: {len(urls)-bocor}")
    if urls:
        print(f"SKOR: {round((len(urls)-bocor)/len(urls)*100)}/100")

def laporan_api_key():
    import urllib.parse, re
    print("=== 183 LAPORAN API KEY FINAL ===")
    print("Pisah pakai koma ya papai")
    data = input("URL papai sendiri: ").strip()
    urls = [u.strip() for u in data.split(",") if u.strip()]
    bahaya = ["api_key","apikey","api-key","key","token","access_token","auth","secret","password","passwd","private_key"]
    bocor = 0
    total_param = 0
    for i, url in enumerate(urls, 1):
        if not url.startswith("http"):
            url = "https://" + url
        q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        total_param += len(q)
        ketemu = [k for k in q if k.lower() in bahaya]
        pola = bool(re.search(r"(sk-|ghp_|AIza|AKIA)[A-Za-z0-9_\-]{10,}", url))
        print(f"\n[{i}] {url}")
        print(f"    Parameter: {len(q)} | Bocor: {', '.join(ketemu) if ketemu else '-'} | Pola key: {'YA' if pola else 'tidak'}")
        if ketemu or pola:
            bocor += 1
            print("    Status: [BAHAYA]")
        else:
            print("    Status: [OK]")
    skor = round((len(urls)-bocor)/len(urls)*100) if urls else 0
    nilai = "A" if skor >= 90 else "B" if skor >= 70 else "C" if skor >= 50 else "D"
    print("\n=== HASIL FINAL ===")
    print(f"Total URL: {len(urls)} | Bocor: {bocor} | Aman: {len(urls)-bocor} | Parameter: {total_param}")
    print(f"SKOR: {skor}/100 | NILAI: {nilai}")
    print("Saran: pindah API key ke header Authorization, jangan di URL ya papai")

def cek_ssrf():
    import urllib.parse, re
    print("=== 184 CEK SSRF PARAMETER ===")
    url = input("URL papai sendiri: ").strip()
    if not url.startswith("http"):
        url = "https://" + url
    curiga = ["url","uri","target","dest","destination","redirect","callback","fetch","proxy","link","site","host","domain","return","next","file","path"]
    dalam = ["localhost","127.0.0.1","0.0.0.0","::1","169.254.169.254","metadata.google","10.","192.168.","172.16.","172.17.","172.18.","172.19.","172.20.","172.21.","172.22.","172.23.","172.24.","172.25.","172.26.","172.27.","172.28.","172.29.","172.30.","172.31."]
    q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
    skor = 100
    if not q:
        print("[OK] Enggak ada parameter")
    for k, v in q.items():
        isi = urllib.parse.unquote(v[0]).lower()
        kena = [d for d in dalam if d in isi]
        if k.lower() in curiga and kena:
            print(f"[BAHAYA] {k} ngarah ke alamat dalam: {kena[0]}")
            skor -= 40
        elif k.lower() in curiga:
            print(f"[WASPADA] {k} parameter URL, cek tujuan nya: {v[0][:40]}")
            skor -= 10
        else:
            print(f"[OK] {k} aman")
    skor = max(0, skor)
    print(f"SKOR: {skor}/100")
    print("Saran: server jangan mau fetch URL dari user tanpa whitelist ya papai")
def cek_path_traversal():
    from urllib.parse import urlparse, parse_qs, unquote
    print("=== 185 CEK PATH TRAVERSAL PARAMETER ===")
    url = input("URL papai sendiri: ").strip()
    if not url.startswith("http"):
        url = "https://" + url
    q = parse_qs(urlparse(url).query)
    if not q:
        print("WASPADA: Tidak ada parameter, contoh ?file=../etc/passwd")
        print("SKOR: 50/100")
        return
    bahaya = ["../", "..\\", "%2e%2e", "/etc/passwd", "boot.ini", "win.ini", "....//"]
    skor = 100
    for nama, nilai in q.items():
        isi = unquote(nilai[0]).lower()
        kena = [b for b in bahaya if b in isi]
        if kena:
            print(f"BAHAYA: {nama}={nilai[0]} -> {kena}")
            skor -= 40
        else:
            print(f"OK: {nama}={nilai[0]}")
    skor = max(skor, 0)
    print(f"SKOR: {skor}/100")
def cek_command_injection():
    from urllib.parse import urlparse, parse_qs, unquote
    print("=== 186 CEK COMMAND INJECTION PARAMETER ===")
    url=input("URL papai sendiri: ").strip()
    q=parse_qs(urlparse(url).query)
    bahaya=[";","&&","||","|",chr(96),"$(",">","<"]
    skor=100
    print("WASPADA: Tidak ada parameter") if not q else None
    skor=50 if not q else skor
    [print(f"BAHAYA: {k}={v[0]}") or globals().__setitem__("x",1) for k,v in q.items() if any(b in unquote(v[0]) for b in bahaya)]
    print(f"SKOR: {skor if not q else (60 if any(any(b in unquote(v[0]) for b in bahaya) for v in q.values()) else 100)}/100")
def laporan_parameter_final():
    from urllib.parse import unquote
    print("=== 187 LAPORAN PARAMETER BAHAYA FINAL ===")
    url=input("URL papai sendiri: ").strip()
    isi=unquote(url).lower()
    cek={"SSRF":["127.0.0.1","localhost","169.254.169.254"],"Path Traversal":["../","/etc/passwd"],"Command Injection":[";","&&","||","|"]}
    skor=100
    for nama,pola in cek.items():
        kena=[p for p in pola if p in isi]
        print(f"BAHAYA {nama}: {kena}" if kena else f"OK {nama}")
        skor-=30 if kena else 0
    print(f"SKOR FINAL: {max(skor,0)}/100")
def cek_ssti():
    from urllib.parse import unquote
    print("=== 188 CEK SSTI PARAMETER ===")
    url=input("URL papai sendiri: ").strip()
    isi=unquote(url).lower()
    pola=["{{","}}",chr(36)+"{","#{","7*7","config","__class__"]
    kena=[p for p in pola if p in isi]
    print(f"BAHAYA SSTI: {kena}" if kena else "OK SSTI")
    print(f"SKOR: {60 if kena else 100}/100")
def cek_xxe():
    from urllib.parse import unquote
    print("=== 189 CEK XXE PARAMETER ===")
    url=input("URL papai sendiri: ").strip()
    isi=unquote(url).lower()
    pola=[chr(33)+"entity",chr(33)+"doctype","system","file:///"]
    kena=[p for p in pola if p in isi]
    print(f"BAHAYA XXE: {kena}" if kena else "OK XXE")
    print(f"SKOR: {60 if kena else 100}/100")
def cek_ldap():
    from urllib.parse import unquote
    print("=== 190 CEK LDAP INJECTION PARAMETER ===")
    url=input("URL papai sendiri: ").strip()
    isi=unquote(url).lower()
    pola=["*)(",")(","*))","uid=*","cn=*","objectclass=*"]
    kena=[p for p in pola if p in isi]
    print(f"BAHAYA LDAP: {kena}" if kena else "OK LDAP")
    print(f"SKOR: {60 if kena else 100}/100")
def laporan_injection_lanjutan():
    from urllib.parse import unquote
    print("=== 191 LAPORAN INJECTION LANJUTAN FINAL ===")
    url=input("URL papai sendiri: ").strip()
    isi=unquote(url).lower()
    cek={"SSTI":["{{","7*7"],"XXE":[chr(33)+"entity","file:///"],"LDAP":["*)(","uid=*"]}
    skor=100
    for nama,pola in cek.items():
        kena=[p for p in pola if p in isi]
        print(f"BAHAYA {nama}: {kena}" if kena else f"OK {nama}")
        skor-=30 if kena else 0
    print(f"SKOR FINAL: {max(skor,0)}/100")
