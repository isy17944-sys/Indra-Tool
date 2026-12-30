import hashlib
import os, socket, re, ssl, urllib.request, urllib.error
from urllib.parse import urlparse
import datetime, base64, random, string, ipaddress, json, time

def pause():
    input("\nTekan Enter buat balik ke menu...")

def cek_username():
    user = input("Username (tanpa @): ").strip().lstrip("@")
    if not re.fullmatch(r"[A-Za-z0-9._]{1,30}", user):
        print("[-] Username tidak valid!")
        print("[-] Cuma boleh huruf, angka, titik . dan underscore _")
        print("[-] Contoh benar: indra123 atau indra_123")
        return
    print("[*] Cek username:", user)

    situs = [
        ("GitHub", f"https://api.github.com/users/{user}", "pasti"),
        ("YouTube", f"https://www.youtube.com/@{user}", "pasti"),
        ("Instagram", f"https://www.instagram.com/{user}/", "manual"),
        ("TikTok", f"https://www.tiktok.com/@{user}", "manual"),
        ("X/Twitter", f"https://x.com/{user}", "manual"),
    ]
    for nama, url, jenis in situs:
        try:
            req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=8) as r:
                kode = r.status
            if jenis == "pasti":
                print(f"[+] {nama}: DITEMUKAN ({kode}) {url}")
            else:
                print(f"[?] {nama}: MUNGKIN ADA ({kode}), cek manual {url}")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                print(f"[-] {nama}: tidak ditemukan (404)")
            else:
                print(f"[?] {nama}: diblokir ({e.code}), cek manual {url}")
        except Exception as e:
            print(f"[-] {nama}: gagal cek ({e})")

def base64_tool():
    import base64
    print("1. Encode (teks jadi kode)")
    print("2. Decode (kode jadi teks)")
    pilih=input("Pilih: ").strip()
    teks=input("Masukin teks/kode: ").strip()
    try:
        if pilih=="1":
            print("Hasil:", base64.b64encode(teks.encode()).decode())
        elif pilih=="2":
            print("Hasil:", base64.b64decode(teks).decode())
        else:
            print("Pilihan salah")
    except Exception as e:
        print("Gagal, kodenya gak valid:", e)

def caesar_cipher():
    teks=input("Masukin teks: ")
    geser=input("Geser berapa (contoh: 3, buat decode pake -3): ").strip()
    geser=int(geser) if geser.lstrip("-").isdigit() else 3
    hasil=""
    for c in teks:
        if c.isalpha():
            awal=65 if c.isupper() else 97
            hasil+=chr((ord(c)-awal+geser)%26+awal)
        else:
            hasil+=c
    print("Hasil:", hasil)

def cek_cuaca():
    url = "https://api.open-meteo.com/v1/forecast?latitude=2.96&longitude=99.06&current=temperature_2m,relative_humidity_2m,wind_speed_10m"
    try:
        data = json.loads(urllib.request.urlopen(url, timeout=5).read())
        sekarang = data["current"]
        print("Cuaca Pematangsiantar sekarang:")
        print("Suhu:", sekarang["temperature_2m"], "C")
        print("Kelembapan:", sekarang["relative_humidity_2m"], "%")
        print("Angin:", sekarang["wind_speed_10m"], "km/jam")
        print("Waktu data:", sekarang["time"])
    except Exception as e:
        print("Gagal ambil cuaca:", e)

def cek_gempa():
    url = "https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&limit=1&orderby=time&minlatitude=-11&maxlatitude=6&minlongitude=95&maxlongitude=141"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = json.loads(urllib.request.urlopen(req, timeout=5).read())
        f = data["features"][0]
        p = f["properties"]
        print("Gempa terbaru di Indonesia (USGS):")
        print("Magnitudo:", p["mag"])
        print("Wilayah:", p["place"])
        print("Kedalaman:", f["geometry"]["coordinates"][2], "km")
        print("Info:", p["url"])
    except Exception as e:
        print("Gagal ambil gempa:", e)

def cek_kurs():
    url = "https://api.frankfurter.app/latest?from=USD&to=IDR"
    try:
        data = json.loads(urllib.request.urlopen(url, timeout=5).read())
        print("Kurs tanggal:", data["date"])
        print("1 USD =", data["rates"]["IDR"], "Rupiah")
    except Exception as e:
        print("Gagal ambil kurs:", e)

def cek_emas():
    try:
        url_emas = "https://api.gold-api.com/price/XAU"
        req = urllib.request.Request(url_emas, headers={"User-Agent": "Mozilla/5.0"})
        emas = json.loads(urllib.request.urlopen(req, timeout=5).read())
        harga_usd = emas["price"]
        url_kurs = "https://api.frankfurter.app/latest?from=USD&to=IDR"
        kurs = json.loads(urllib.request.urlopen(url_kurs, timeout=5).read())
        rupiah = kurs["rates"]["IDR"]
        per_gram = harga_usd * rupiah / 31.1035
        print("Harga emas dunia:")
        print("1 troy ounce =", harga_usd, "USD")
        print("Kurs 1 USD =", rupiah, "Rupiah")
        print("Kira-kira 1 gram =", round(per_gram), "Rupiah")
    except Exception as e:
        print("Gagal ambil harga emas:", e)

def cek_bitcoin():
    try:
        url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd,idr"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = json.loads(urllib.request.urlopen(req, timeout=5).read())
        btc = data["bitcoin"]
        print("Harga Bitcoin sekarang:")
        print("1 BTC =", btc["usd"], "USD")
        print("1 BTC =", btc["idr"], "Rupiah")
    except Exception as e:
        print("Gagal ambil harga Bitcoin:", e)

def cek_sholat():
    try:
        url = "https://api.aladhan.com/v1/timingsByCity?city=Pematangsiantar&country=Indonesia&method=20"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = json.loads(urllib.request.urlopen(req, timeout=5).read())
        t = data["data"]["timings"]
        print("Jadwal sholat Pematangsiantar hari ini:")
        print("Subuh  :", t["Fajr"])
        print("Dzuhur :", t["Dhuhr"])
        print("Ashar  :", t["Asr"])
        print("Maghrib:", t["Maghrib"])
        print("Isya   :", t["Isha"])
    except Exception as e:
        print("Gagal ambil jadwal sholat:", e)

def cek_kota():
    nama = input("Nama kota (contoh: jakarta): ").strip().replace(" ", "%20")
    try:
        url = "https://geocoding-api.open-meteo.com/v1/search?name=" + nama + "&count=1&language=id"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = json.loads(urllib.request.urlopen(req, timeout=5).read())
        k = data["results"][0]
        print("Kota    :", k["name"])
        print("Negara  :", k["country"])
        print("Provinsi:", k.get("admin1", "-"))
        print("Penduduk:", k.get("population", "-"))
        print("Latitude:", k["latitude"])
        print("Longitude:", k["longitude"])
    except Exception as e:
        print("Gagal / kota tidak ketemu:", e)

def tebak_umur():
    nama = input("Nama (contoh: indra): ").strip().replace(" ", "%20")
    try:
        url = "https://api.agify.io?name=" + nama
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = json.loads(urllib.request.urlopen(req, timeout=5).read())
        print("Nama:", data["name"])
        print("Tebakan umur rata-rata:", data["age"])
        print("Dari data sebanyak:", data["count"], "orang")
    except Exception as e:
        print("Gagal tebak umur:", e)

def tebak_gender():
    nama = input("Nama (contoh: indra): ").strip().replace(" ", "%20")
    try:
        url = "https://api.genderize.io?name=" + nama
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = json.loads(urllib.request.urlopen(req, timeout=5).read())
        print("Nama:", data["name"])
        print("Tebakan gender:", data["gender"])
        print("Yakin:", int(data["probability"] * 100), "%")
        print("Dari data sebanyak:", data["count"], "orang")
    except Exception as e:
        print("Gagal tebak gender:", e)

def fakta_hari_ini():
    try:
        url = "https://uselessfacts.jsph.pl/api/v2/facts/today?language=en"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = json.loads(urllib.request.urlopen(req, timeout=5).read())
        print("Fakta hari ini:")
        print(data["text"])
    except Exception as e:
        print("Gagal ambil fakta:", e)

def cek_github():
    nama = input("Username GitHub (Enter = isy17944-sys): ").strip() or "isy17944-sys"
    try:
        url = "https://api.github.com/users/" + nama
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = json.loads(urllib.request.urlopen(req, timeout=5).read())
        print("Username :", data["login"])
        print("Nama     :", data.get("name"))
        print("Repo publik:", data["public_repos"])
        print("Followers:", data["followers"])
        print("Following:", data["following"])
        print("Gabung   :", data["created_at"][:10])
        print("Profil   :", data["html_url"])
    except Exception as e:
        print("Gagal ambil GitHub:", e)

def lowongan_remote():
    try:
        url = "https://remoteok.com/api"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = json.loads(urllib.request.urlopen(req, timeout=10).read())
        print("Lowongan remote terbaru:")
        for job in data[1:6]:
            print("-", job.get("position"), "di", job.get("company"))
            print("  Gaji USD:", job.get("salary_min"), "-", job.get("salary_max"))
            print(" ", job.get("url"))
    except Exception as e:
        print("Gagal ambil lowongan:", e)

def kalkulator_tabungan():
    from datetime import date, timedelta
    try:
        target = int(input("Target tabungan (Rp): "))
        punya = int(input("Sudah punya (Rp): "))
        per_hari = int(input("Nabung per hari (Rp): "))
        kurang = target - punya
        if kurang <= 0:
            print("Target sudah tercapai sayang!")
            return
        hari = (kurang + per_hari - 1) // per_hari
        tanggal = date.today() + timedelta(days=hari)
        print("Kurang:", kurang, "Rupiah")
        print("Butuh:", hari, "hari / kira-kira", round(hari/30, 1), "bulan")
        print("Kira-kira tercapai:", tanggal)
    except Exception as e:
        print("Input salah, pakai angka saja:", e)

def info_libur():
    try:
        data = []
        for tahun in [datetime.date.today().year, datetime.date.today().year + 1]:
            url = f"https://date.nager.at/api/v3/PublicHolidays/{tahun}/ID"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            data += json.loads(urllib.request.urlopen(req, timeout=10).read())
        hari_ini = datetime.date.today().isoformat()
        libur = [x for x in data if x.get("date", "") >= hari_ini]
        print("Hari libur terdekat:")
        for x in libur[:5]:
            print("-", x.get("date"), ":", x.get("localName"))
        if not libur:
            print("Tidak ada data libur sisa tahun ini.")
    except Exception as e:
        print("Gagal ambil hari libur:", e)

def terjemah():
    from urllib.parse import quote
    try:
        print("1. Indonesia ke Inggris")
        print("2. Inggris ke Indonesia")
        arah = input("Pilih arah (1/2): ").strip()
        teks = input("Ketik kalimatnya: ").strip()
        if not teks:
            print("Kalimatnya kosong papai.")
            return
        pasangan = "id|en" if arah == "1" else "en|id"
        url = "https://api.mymemory.translated.net/get?q=" + quote(teks) + "&langpair=" + quote(pasangan)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = json.loads(urllib.request.urlopen(req, timeout=10).read())
        print("Hasil terjemahan:")
        print(data["responseData"]["translatedText"])
    except Exception as e:
        print("Gagal menerjemahkan:", e)

def bikin_qr():
    from urllib.parse import quote
    try:
        teks = input("Masukkan link/teks buat QR: ").strip()
        if not teks:
            print("Teksnya kosong papai.")
            return
        url = "https://api.qrserver.com/v1/create-qr-code/?size=400x400&data=" + quote(teks)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        gambar = urllib.request.urlopen(req, timeout=15).read()
        with open("qr_indra.png", "wb") as f:
            f.write(gambar)
        print("QR berhasil dibuat: qr_indra.png")
        print("Isi QR:", teks)
    except Exception as e:
        print("Gagal bikin QR:", e)

def hitung_umur():
    try:
        teks = input("Tanggal lahir (tahun-bulan-tanggal, contoh 2000-01-15): ").strip()
        lahir = datetime.datetime.strptime(teks, "%Y-%m-%d").date()
        hari_ini = datetime.date.today()
        tahun = hari_ini.year - lahir.year
        bulan = hari_ini.month - lahir.month
        hari = hari_ini.day - lahir.day
        if hari < 0:
            bulan -= 1
            hari += 30
        if bulan < 0:
            tahun -= 1
            bulan += 12
        print("Umur papai:", tahun, "tahun", bulan, "bulan", hari, "hari")
        ultah = lahir.replace(year=hari_ini.year)
        if ultah < hari_ini:
            ultah = ultah.replace(year=hari_ini.year + 1)
        print("Ulang tahun berikutnya:", ultah, "lagi", (ultah - hari_ini).days, "hari")
    except Exception as e:
        print("Format salah papai, contoh 2000-01-15 :", e)

def hitung_hari_target():
    from datetime import datetime, date
    print("\n=== HITUNG HARI MENUJU TARGET ===")
    print("Contoh isi: 31-12-2027")
    teks = input("Tanggal target (DD-MM-YYYY): ").strip()
    try:
        target = datetime.strptime(teks, "%d-%m-%Y").date()
    except:
        print("Formatnya salah papai, contohnya 31-12-2027 ya")
        input("\nTekan Enter buat balik ke menu...")
        return
    hari_ini = date.today()
    sisa = (target - hari_ini).days
    print(f"\nHari ini : {hari_ini.strftime('%d-%m-%Y')}")
    print(f"Target   : {target.strftime('%d-%m-%Y')}")
    if sisa > 0:
        print(f"Sisa     : {sisa} hari lagi")
        print(f"           {sisa // 7} minggu {sisa % 7} hari")
        print(f"           sekitar {sisa // 30} bulan")
        print("Semangat papai, masih ada waktu buat persiapan!")
    elif sisa == 0:
        print("HARI INI papai! Targetnya hari ini!")
    else:
        print(f"Udah lewat {abs(sisa)} hari yang lalu papai")
    input("\nTekan Enter buat balik ke menu...")

def backup_tool():
    import os, zipfile
    from datetime import datetime
    print("\n=== BACKUP INDRA-TOOL ===")
    tanggal = datetime.now().strftime("%Y%m%d-%H%M")
    nama_zip = f"backup-indra-tool-{tanggal}.zip"
    jumlah = 0
    with zipfile.ZipFile(nama_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk("."):
            if ".git" in dirs:
                dirs.remove(".git")
            if "__pycache__" in dirs:
                dirs.remove("__pycache__")
            for f in files:
                if f.endswith(".zip"):
                    continue
                path = os.path.join(root, f)
                z.write(path)
                print(f"  + {path}")
                jumlah += 1
    ukuran = os.path.getsize(nama_zip) / 1024
    print(f"\nBerhasil papai! {jumlah} file dibungkus")
    print(f"File backup: {nama_zip} ({ukuran:.1f} KB)")
    print("Simpan file ini juga di luar Termux ya, misal kirim ke WA sendiri")
    input("\nTekan Enter buat balik ke menu...")

def bikin_link_wa():
    from urllib.parse import quote
    print("\n=== BIKIN LINK WA JUALAN ===")
    nomor = input("Nomor WA (contoh 081234567890): ").strip()
    angka = "".join(c for c in nomor if c.isdigit())
    if angka.startswith("0"):
        angka = "62" + angka[1:]
    if len(angka) < 10:
        print("Nomornya kependekan papai, cek lagi ya")
        input("\nTekan Enter buat balik ke menu...")
        return
    pesan = input("Pesan otomatis (contoh: Halo, saya mau tanya): ").strip()
    if pesan:
        link = f"https://wa.me/{angka}?text={quote(pesan)}"
    else:
        link = f"https://wa.me/{angka}"
    print(f"\nNomor : +{angka}")
    print(f"Link  : {link}")
    print("\nCopy link itu, tempel di status WA / TikTok / Facebook papai.")
    print("Orang klik, langsung masuk chat papai, pesannya udah keisi sendiri.")
    input("\nTekan Enter buat balik ke menu...")

def catat_hutang():
    import json, os
    from datetime import date
    file = "hutang.json"
    def rp(n):
        return "Rp" + f"{n:,}".replace(",", ".")
    def muat():
        if os.path.exists(file):
            with open(file) as f:
                return json.load(f)
        return []
    def simpan(data):
        with open(file, "w") as f:
            json.dump(data, f, indent=2)
    while True:
        data = muat()
        print("\n=== CATATAN HUTANG PIUTANG ===")
        print("1. Tambah catatan")
        print("2. Lihat semua")
        print("3. Tandai lunas / hapus")
        print("0. Balik ke menu utama")
        pilih = input("Pilih: ").strip()
        if pilih == "1":
            nama = input("Nama orang: ").strip()
            try:
                jumlah = int(input("Jumlah Rp (contoh 50000): "))
            except:
                print("Jumlahnya harus angka papai")
                continue
            ket = input("Keterangan (boleh kosong): ").strip()
            data.append({"nama": nama, "jumlah": jumlah, "ket": ket, "tanggal": str(date.today())})
            simpan(data)
            print(f"Tercatat: {nama} {rp(jumlah)}")
        elif pilih == "2":
            if not data:
                print("Belum ada catatan papai")
            total = 0
            for i, d in enumerate(data, 1):
                print(f"{i}. {d['nama']} - {rp(d['jumlah'])} - {d['tanggal']} - {d['ket']}")
                total += d['jumlah']
            if data:
                print(f"TOTAL: {rp(total)}")
        elif pilih == "3":
            for i, d in enumerate(data, 1):
                print(f"{i}. {d['nama']} - {rp(d['jumlah'])}")
            try:
                no = int(input("Nomor yang lunas: "))
                hapus = data.pop(no - 1)
                simpan(data)
                print(f"Lunas: {hapus['nama']} {rp(hapus['jumlah'])}")
            except:
                print("Nomornya salah papai")
        elif pilih == "0":
            break

def hitung_untung_jualan():
    def rp(n):
        return "Rp" + f"{int(n):,}".replace(",", ".")
    print("\n=== HITUNG UNTUNG JUALAN ===")
    try:
        modal = int(input("Modal per barang Rp: "))
        harga = int(input("Harga jual Rp: "))
        laku = int(input("Laku berapa biji: "))
    except:
        print("Isinya harus angka papai")
        input("\nTekan Enter buat balik ke menu...")
        return
    untung_biji = harga - modal
    total_modal = modal * laku
    total_masuk = harga * laku
    untung_bersih = untung_biji * laku
    persen = (untung_biji / modal * 100) if modal else 0
    print(f"\nUntung per biji : {rp(untung_biji)}")
    print(f"Total modal     : {rp(total_modal)}")
    print(f"Total duit masuk: {rp(total_masuk)}")
    print(f"UNTUNG BERSIH   : {rp(untung_bersih)} ({persen:.0f}%)")
    if untung_bersih > 0:
        print("Untung papai, lanjutkan!")
    elif untung_bersih == 0:
        print("Balik modal doang papai")
    else:
        print("Rugi papai, harga jualnya naikin dikit")
    input("\nTekan Enter buat balik ke menu...")

def buku_kas():
    import json, os
    from datetime import date
    file = "kas.json"
    def rp(n):
        return "Rp" + f"{int(n):,}".replace(",", ".")
    def muat():
        if os.path.exists(file):
            with open(file) as f:
                return json.load(f)
        return []
    def simpan(data):
        with open(file, "w") as f:
            json.dump(data, f, indent=2)
    while True:
        data = muat()
        saldo = sum(d["jumlah"] if d["jenis"] == "masuk" else -d["jumlah"] for d in data)
        print("\n=== BUKU KAS HARIAN ===")
        print(f"Saldo papai sekarang: {rp(saldo)}")
        print("1. Duit masuk")
        print("2. Duit keluar")
        print("3. Lihat riwayat")
        print("0. Balik ke menu utama")
        pilih = input("Pilih: ").strip()
        if pilih in ("1", "2"):
            jenis = "masuk" if pilih == "1" else "keluar"
            try:
                jumlah = int(input(f"Jumlah {jenis} Rp: "))
            except:
                print("Harus angka papai")
                continue
            ket = input("Keterangan: ").strip()
            data.append({"jenis": jenis, "jumlah": jumlah, "ket": ket, "tanggal": str(date.today())})
            simpan(data)
            print(f"Tercatat {jenis} {rp(jumlah)} - {ket}")
        elif pilih == "3":
            if not data:
                print("Belum ada riwayat papai")
            for d in data[-20:]:
                tanda = "+" if d["jenis"] == "masuk" else "-"
                print(f"{d['tanggal']} {tanda}{rp(d['jumlah'])} {d['ket']}")
        elif pilih == "0":
            break

def daftar_tugas():
    import json, os
    file = "tugas.json"
    def muat():
        if os.path.exists(file):
            with open(file) as f:
                return json.load(f)
        return []
    def simpan(data):
        with open(file, "w") as f:
            json.dump(data, f, indent=2)
    while True:
        data = muat()
        belum = sum(1 for d in data if not d["selesai"])
        print("\n=== DAFTAR TUGAS PAPAI ===")
        print(f"Belum selesai: {belum} tugas")
        print("1. Tambah tugas")
        print("2. Lihat semua")
        print("3. Tandai selesai")
        print("4. Hapus yang udah selesai")
        print("0. Balik ke menu utama")
        pilih = input("Pilih: ").strip()
        if pilih == "1":
            teks = input("Tugasnya apa papai: ").strip()
            if teks:
                data.append({"teks": teks, "selesai": False})
                simpan(data)
                print(f"Tercatat: {teks}")
        elif pilih == "2":
            if not data:
                print("Kosong papai, santai dulu")
            for i, d in enumerate(data, 1):
                tanda = "[x]" if d["selesai"] else "[ ]"
                print(f"{i}. {tanda} {d['teks']}")
        elif pilih == "3":
            for i, d in enumerate(data, 1):
                tanda = "[x]" if d["selesai"] else "[ ]"
                print(f"{i}. {tanda} {d['teks']}")
            try:
                no = int(input("Nomor yang selesai: "))
                data[no - 1]["selesai"] = True
                simpan(data)
                print(f"Mantap, selesai: {data[no-1]['teks']}")
            except:
                print("Nomornya salah papai")
        elif pilih == "4":
            data = [d for d in data if not d["selesai"]]
            simpan(data)
            print("Yang selesai udah dibersihin papai")
        elif pilih == "0":
            break

def ringkasan_papai():
    import json, os
    from datetime import date
    def rp(n):
        return "Rp" + f"{int(n):,}".replace(",", ".")
    def muat(file):
        if os.path.exists(file):
            with open(file) as f:
                return json.load(f)
        return []
    kas = muat("kas.json")
    saldo = sum(d["jumlah"] if d["jenis"] == "masuk" else -d["jumlah"] for d in kas)
    hutang = muat("hutang.json")
    total_hutang = sum(d["jumlah"] for d in hutang)
    tugas = muat("tugas.json")
    belum = [d["teks"] for d in tugas if not d["selesai"]]
    print("\n==============================")
    print("      RINGKASAN PAPAI")
    print("==============================")
    print(f"Tanggal        : {date.today().strftime('%d-%m-%Y')}")
    print(f"Saldo buku kas : {rp(saldo)}")
    print(f"Hutang piutang : {rp(total_hutang)} ({len(hutang)} catatan)")
    print(f"Tugas belum    : {len(belum)}")
    for t in belum:
        print(f"  [ ] {t}")
    print("==============================")
    print("Semangat papai, satu-satu diberesin!")
    input("\nTekan Enter buat balik ke menu...")

def cek_operator():
    print("\n=== CEK OPERATOR NOMOR HP ===")
    nomor = input("Masukkan nomor (08xx): ").strip().replace(" ","").replace("-","")
    if nomor.startswith("+62"): nomor = "0" + nomor[3:]
    if nomor.startswith("62"): nomor = "0" + nomor[2:]
    awalan = nomor[:4]
    data = {
        "Telkomsel": ["0811","0812","0813","0821","0822","0823","0851","0852","0853"],
        "Indosat": ["0814","0815","0816","0855","0856","0857","0858"],
        "XL": ["0817","0818","0819","0859","0877","0878"],
        "Axis": ["0831","0832","0833","0838"],
        "Tri": ["0895","0896","0897","0898","0899"],
        "Smartfren": ["0881","0882","0883","0884","0885","0886","0887","0888","0889"],
        "by.U": ["0851"],
    }
    hasil = "Tidak diketahui"
    for op, daftar in data.items():
        if awalan in daftar:
            hasil = op
            break
    print(f"Nomor   : {nomor}")
    print(f"Awalan  : {awalan}")
    print(f"Operator: {hasil}")

def hitung_diskon():
    print("\n=== HITUNG DISKON ===")
    try:
        harga = float(input("Harga awal Rp: ").replace(".","").replace(",",""))
        diskon = float(input("Diskon %: "))
        potongan = harga * diskon / 100
        bayar = harga - potongan
        print(f"Harga awal : Rp{harga:,.0f}")
        print(f"Diskon     : {diskon}% = Rp{potongan:,.0f}")
        print(f"Bayar      : Rp{bayar:,.0f}")
    except:
        print("Input salah, masukin angka aja papai")

def rupiah_terbilang():
    print("\n=== RUPIAH JADI TERBILANG ===")
    satuan = ["","satu","dua","tiga","empat","lima","enam","tujuh","delapan","sembilan","sepuluh","sebelas"]
    def kata(n):
        if n < 12: return satuan[n]
        if n < 20: return kata(n-10) + " belas"
        if n < 100: return kata(n//10) + " puluh " + kata(n%10)
        if n < 200: return "seratus " + kata(n-100)
        if n < 1000: return kata(n//100) + " ratus " + kata(n%100)
        if n < 2000: return "seribu " + kata(n-1000)
        if n < 1000000: return kata(n//1000) + " ribu " + kata(n%1000)
        if n < 1000000000: return kata(n//1000000) + " juta " + kata(n%1000000)
        return kata(n//1000000000) + " miliar " + kata(n%1000000000)
    try:
        angka = int(input("Masukkan Rp: ").replace(".","").replace(",",""))
        hasil = "nol" if angka == 0 else " ".join(kata(angka).split())
        print(f"Rp{angka:,} = {hasil} rupiah")
    except:
        print("Input salah, angka aja papai")

def bagi_tagihan():
    print("\n=== BAGI TAGIHAN PATUNGAN ===")
    try:
        total = float(input("Total tagihan Rp: ").replace(".","").replace(",",""))
        orang = int(input("Dibagi berapa orang: "))
        if orang <= 0:
            print("Orang harus lebih dari 0 papai")
            return
        per = total / orang
        print(f"Total   : Rp{total:,.0f}")
        print(f"Orang   : {orang}")
        print(f"Per orang: Rp{per:,.0f}")
    except:
        print("Input salah, angka aja papai")

def konversi_satuan():
    print("\n=== KONVERSI SATUAN ===")
    print("1. Km ke Meter")
    print("2. Meter ke Km")
    print("3. Kg ke Gram")
    print("4. Gram ke Kg")
    print("5. Celcius ke Fahrenheit")
    print("6. Jam ke Menit")
    pilih = input("Pilih 1-6: ").strip()
    try:
        nilai = float(input("Masukkan nilai: "))
        if pilih == "1": print(f"{nilai} km = {nilai*1000:,.0f} meter")
        elif pilih == "2": print(f"{nilai} meter = {nilai/1000} km")
        elif pilih == "3": print(f"{nilai} kg = {nilai*1000:,.0f} gram")
        elif pilih == "4": print(f"{nilai} gram = {nilai/1000} kg")
        elif pilih == "5": print(f"{nilai} C = {nilai*9/5+32} F")
        elif pilih == "6": print(f"{nilai} jam = {nilai*60:,.0f} menit")
        else: print("Pilihan salah papai")
    except:
        print("Input salah, angka aja papai")

def cek_plat():
    print("\n=== CEK PLAT NOMOR DAERAH ===")
    plat = input("Masukkan plat (contoh BK 1234 ABC): ").strip().upper()
    kode = ""
    for huruf in plat:
        if huruf.isalpha(): kode += huruf
        else: break
    data = {
        "BK":"Sumatera Utara","BB":"Tapanuli / Sibolga","BL":"Aceh","BA":"Sumatera Barat",
        "BM":"Riau","BP":"Kepulauan Riau","BH":"Jambi","BD":"Bengkulu","BG":"Sumatera Selatan",
        "BN":"Bangka Belitung","BE":"Lampung","B":"Jakarta / Depok / Bekasi","D":"Bandung",
        "F":"Bogor / Sukabumi / Cianjur","E":"Cirebon","T":"Karawang / Purwakarta",
        "H":"Semarang","K":"Pati / Kudus","G":"Pekalongan / Tegal","R":"Banyumas",
        "AB":"Yogyakarta","AA":"Magelang / Purworejo","AD":"Solo / Surakarta",
        "L":"Surabaya","W":"Sidoarjo / Gresik","N":"Malang","S":"Bojonegoro / Tuban",
        "P":"Jember / Banyuwangi","DK":"Bali","DR":"Lombok","DH":"Kupang NTT",
        "KB":"Kalimantan Barat","KH":"Kalimantan Tengah","DA":"Kalimantan Selatan",
        "KT":"Kalimantan Timur","KU":"Kalimantan Utara","DB":"Sulawesi Utara",
        "DD":"Makassar","DT":"Sulawesi Tenggara","DN":"Sulawesi Tengah",
        "DM":"Gorontalo","PA":"Papua","PB":"Papua Barat"
    }
    print(f"Plat  : {plat}")
    print(f"Kode  : {kode}")
    print(f"Daerah: {data.get(kode, 'Tidak diketahui')}")

def hitung_cicilan():
    print("\n=== HITUNG CICILAN BULANAN ===")
    try:
        harga = float(input("Harga barang Rp: ").replace(".","").replace(",",""))
        dp = float(input("DP / uang muka Rp (0 kalau gak ada): ").replace(".","").replace(",",""))
        bulan = int(input("Cicilan berapa bulan: "))
        bunga = float(input("Bunga per bulan % (0 kalau gak ada): "))
        sisa = harga - dp
        pokok = sisa / bulan
        bunga_rp = sisa * bunga / 100
        per_bulan = pokok + bunga_rp
        print(f"Harga    : Rp{harga:,.0f}")
        print(f"DP       : Rp{dp:,.0f}")
        print(f"Sisa     : Rp{sisa:,.0f}")
        print(f"Per bulan: Rp{per_bulan:,.0f} selama {bulan} bulan")
    except:
        print("Input salah, angka aja papai")

def hitung_gaji():
    print("\n=== HITUNG GAJI ===")
    try:
        per_hari = float(input("Gaji per hari Rp: ").replace(".","").replace(",",""))
        hari = int(input("Kerja berapa hari: "))
        lembur = float(input("Uang lembur total Rp (0 kalau gak ada): ").replace(".","").replace(",",""))
        total = per_hari * hari + lembur
        print(f"Per hari : Rp{per_hari:,.0f} x {hari} hari")
        print(f"Lembur   : Rp{lembur:,.0f}")
        print(f"TOTAL    : Rp{total:,.0f}")
    except:
        print("Input salah, angka aja papai")

def hitung_bbm():
    print("\n=== HITUNG BBM ===")
    try:
        jarak = float(input("Jarak perjalanan km: "))
        konsumsi = float(input("Motor 1 liter bisa berapa km (contoh 40): "))
        harga = float(input("Harga BBM per liter Rp: ").replace(".","").replace(",",""))
        liter = jarak / konsumsi
        biaya = liter * harga
        print(f"Jarak : {jarak} km")
        print(f"Butuh : {liter:.2f} liter")
        print(f"Biaya : Rp{biaya:,.0f}")
    except:
        print("Input salah, angka aja papai")

def nomor_penting():
    import json, os
    file = "nomor_penting.json"
    data = json.load(open(file)) if os.path.exists(file) else []
    print("\n=== NOMOR PENTING ===")
    print("1. Lihat daftar")
    print("2. Tambah nomor")
    pilih = input("Pilih 1-2: ").strip()
    if pilih == "1":
        if not data: print("Belum ada nomor papai")
        for i, d in enumerate(data, 1):
            print(f"{i}. {d['nama']} - {d['nomor']}")
    elif pilih == "2":
        nama = input("Nama: ").strip()
        nomor = input("Nomor HP: ").strip()
        data.append({"nama": nama, "nomor": nomor})
        json.dump(data, open(file, "w"))
        print(f"Tersimpan: {nama} - {nomor}")
    else:
        print("Pilihan salah papai")

def stok_barang():
    import json, os
    file = "stok.json"
    data = json.load(open(file)) if os.path.exists(file) else {}
    print("\n=== STOK BARANG ===")
    print("1. Lihat stok")
    print("2. Tambah barang")
    print("3. Kurangin stok")
    pilih = input("Pilih 1-3: ")
    if pilih == "1":
        if not data:
            print("Stok kosong papai")
        for nama, jml in data.items():
            print(f"- {nama}: {jml}")
    elif pilih == "2":
        nama = input("Nama barang: ").lower()
        jml = int(input("Jumlah tambah: "))
        data[nama] = data.get(nama, 0) + jml
        json.dump(data, open(file, "w"))
        print(f"Tersimpan: {nama} jadi {data[nama]}")
    elif pilih == "3":
        nama = input("Nama barang: ").lower()
        jml = int(input("Jumlah keluar: "))
        if nama in data:
            data[nama] = max(0, data[nama] - jml)
            json.dump(data, open(file, "w"))
            print(f"Sisa {nama}: {data[nama]}")
        else:
            print("Barang gak ada papai")

def daftar_belanja():
    import json, os
    file = "belanja.json"
    data = json.load(open(file)) if os.path.exists(file) else []
    print("\n=== DAFTAR BELANJA ===")
    print("1. Lihat daftar")
    print("2. Tambah belanjaan")
    print("3. Tandai udah kebeli")
    pilih = input("Pilih 1-3: ")
    if pilih == "1":
        if not data:
            print("Daftar kosong papai")
        for i, item in enumerate(data, 1):
            tanda = "x" if item["sudah"] else " "
            print(f"{i}. [{tanda}] {item['nama']}")
    elif pilih == "2":
        nama = input("Mau beli apa: ")
        data.append({"nama": nama, "sudah": False})
        json.dump(data, open(file, "w"))
        print(f"Masuk daftar: {nama}")
    elif pilih == "3":
        for i, item in enumerate(data, 1):
            tanda = "x" if item["sudah"] else " "
            print(f"{i}. [{tanda}] {item['nama']}")
        nomor = int(input("Nomor yang udah kebeli: "))
        if 1 <= nomor <= len(data):
            data[nomor-1]["sudah"] = True
            json.dump(data, open(file, "w"))
            print(f"Kecentang: {data[nomor-1]['nama']}")
        else:
            print("Nomornya gak ada papai")

def hitung_luas():
    print("\n=== HITUNG LUAS ===")
    print("1. Persegi panjang")
    print("2. Segitiga")
    print("3. Lingkaran")
    pilih = input("Pilih 1-3: ")
    if pilih == "1":
        p = float(input("Panjang (m): "))
        l = float(input("Lebar (m): "))
        print(f"Luasnya: {p*l:g} m2")
    elif pilih == "2":
        a = float(input("Alas (m): "))
        t = float(input("Tinggi (m): "))
        print(f"Luasnya: {a*t/2:g} m2")
    elif pilih == "3":
        r = float(input("Jari-jari (m): "))
        print(f"Luasnya: {3.14*r*r:.2f} m2")
    else:
        print("Pilihan gak ada papai")

def hitung_zakat():
    print("\n=== HITUNG ZAKAT PENGHASILAN ===")
    gaji = float(input("Penghasilan sebulan (Rp): "))
    zakat = gaji * 0.025
    print(f"Zakat 2,5%: Rp{zakat:,.0f}".replace(",", "."))
    print(f"Sisa bersih: Rp{gaji-zakat:,.0f}".replace(",", "."))

def timer_mundur():
    import time
    print("\n=== TIMER HITUNG MUNDUR ===")
    menit = float(input("Berapa menit: "))
    detik = int(menit * 60)
    while detik > 0:
        m, s = divmod(detik, 60)
        print(f"\rSisa: {m:02d}:{s:02d} ", end="")
        time.sleep(1)
        detik -= 1
    print("\rSelesai papai! Waktunya habis 🔔")

def catatan_harian():
    import json, os
    from datetime import date
    file = "jurnal.json"
    data = json.load(open(file)) if os.path.exists(file) else []
    print("\n=== CATATAN HARIAN ===")
    print("1. Lihat catatan")
    print("2. Tulis catatan hari ini")
    pilih = input("Pilih 1-2: ")
    if pilih == "1":
        if not data:
            print("Belum ada catatan papai")
        for item in data:
            print(f"[{item['tanggal']}] {item['isi']}")
    elif pilih == "2":
        isi = input("Tulis apa hari ini: ")
        data.append({"tanggal": str(date.today()), "isi": isi})
        json.dump(data, open(file, "w"))
        print("Kesimpan papai")

def konversi_suhu():
    print("\n=== KONVERSI SUHU ===")
    print("1. Celcius ke Fahrenheit")
    print("2. Fahrenheit ke Celcius")
    print("3. Celcius ke Kelvin")
    pilih = input("Pilih 1-3: ")
    suhu = float(input("Suhunya berapa: "))
    if pilih == "1":
        print(f"{suhu:g} C = {suhu*9/5+32:g} F")
    elif pilih == "2":
        print(f"{suhu:g} F = {(suhu-32)*5/9:.1f} C")
    elif pilih == "3":
        print(f"{suhu:g} C = {suhu+273.15:g} K")
    else:
        print("Pilihan gak ada papai")

def undian_acak():
    import random
    print("\n=== UNDIAN ACAK ===")
    teks = input("Nama-nama, pisah koma: ")
    nama = [n.strip() for n in teks.split(",") if n.strip()]
    if not nama:
        print("Namanya kosong papai")
        return
    print(f"Peserta: {len(nama)} orang")
    print(f"Pemenangnya: {random.choice(nama)} 🎉")

def cek_hari_tanggal():
    from datetime import date
    print("\n=== CEK HARI DARI TANGGAL ===")
    teks = input("Tanggal (YYYY-MM-DD): ")
    try:
        t = date.fromisoformat(teks)
    except:
        print("Formatnya salah papai, contoh: 2026-12-30")
        return
    hari = ["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"]
    print(f"{teks} itu hari {hari[t.weekday()]}")

def stopwatch():
    import time
    print("\n=== STOPWATCH ===")
    input("Tekan Enter buat mulai...")
    mulai = time.time()
    input("Jalan... tekan Enter buat berhenti")
    total = time.time() - mulai
    m, s = divmod(int(total), 60)
    print(f"Waktunya: {m} menit {s} detik")

def hitung_persen():
    print("\n=== HITUNG PERSEN ===")
    print("1. Berapa persen dari angka")
    print("2. Naik/turun berapa persen")
    pilih = input("Pilih 1-2: ")
    if pilih == "1":
        persen = float(input("Persennya: "))
        angka = float(input("Dari angka: "))
        print(f"{persen:g}% dari {angka:g} = {persen/100*angka:g}")
    elif pilih == "2":
        awal = float(input("Angka awal: "))
        akhir = float(input("Angka akhir: "))
        print(f"Berubah {(akhir-awal)/awal*100:.1f}%")
    else:
        print("Pilihan gak ada papai")

def hitung_kembalian():
    print("\n=== HITUNG KEMBALIAN ===")
    total = float(input("Total belanja (Rp): "))
    bayar = float(input("Uang bayar (Rp): "))
    if bayar < total:
        print(f"Kurang Rp{total-bayar:,.0f} papai".replace(",", "."))
    else:
        print(f"Kembaliannya: Rp{bayar-total:,.0f}".replace(",", "."))

def hitung_rata():
    print("\n=== HITUNG RATA-RATA ===")
    teks = input("Angka-angka, pisah koma: ")
    angka = [float(a) for a in teks.split(",") if a.strip()]
    if not angka:
        print("Angkanya kosong papai")
        return
    print(f"Jumlah data: {len(angka)}")
    print(f"Rata-rata: {sum(angka)/len(angka):g}")
    print(f"Paling gede: {max(angka):g}")
    print(f"Paling kecil: {min(angka):g}")

def hitung_kata():
    print("\n=== HITUNG KATA ===")
    teks = input("Tulis kalimatnya: ")
    kata = teks.split()
    print(f"Jumlah kata: {len(kata)}")
    print(f"Jumlah huruf: {len(teks.replace(' ', ''))}")
    print(f"Kebalikannya: {teks[::-1]}")

def cek_angka():
    print("\n=== CEK ANGKA ===")
    n = int(input("Angkanya: "))
    print("Genap" if n % 2 == 0 else "Ganjil")
    prima = n > 1 and all(n % i != 0 for i in range(2, int(n**0.5)+1))
    print("Prima" if prima else "Bukan prima")

def konversi_waktu():
    print("\n=== KONVERSI WAKTU ===")
    detik = int(input("Berapa detik: "))
    jam, sisa = divmod(detik, 3600)
    menit, d = divmod(sisa, 60)
    print(f"{detik} detik = {jam} jam {menit} menit {d} detik")

def bikin_username():
    import random
    print("\n=== BIKIN USERNAME ===")
    nama = input("Nama dasar: ").lower().replace(" ", "")
    akhiran = ["keren", "pro", "gaming", "official", "real", "x", "id"]
    for i in range(5):
        print(f"{i+1}. {nama}{random.choice(akhiran)}{random.randint(1,99)}")

def hitung_diskon():
    print("\n=== HITUNG DISKON ===")
    harga = float(input("Harga awal (Rp): "))
    diskon = float(input("Diskon persen: "))
    potongan = harga * diskon / 100
    print(f"Potongan: Rp{potongan:,.0f}".replace(",", "."))
    print(f"Bayar: Rp{harga-potongan:,.0f}".replace(",", "."))

def motivasi_hari_ini():
    import random
    kata = [
        "Pelan-pelan asal jalan, papai pasti sampai.",
        "Hari ini capek, besok jadi cerita bangga.",
        "Gak usah bandingin sama orang, bandingin sama papai kemarin.",
        "Satu menu lagi, satu langkah lagi.",
        "Yang penting gak berhenti.",
    ]
    print("\n=== MOTIVASI HARI INI ===")
    print(random.choice(kata))

def tentang_tool():
    from datetime import date
    print("\n==============================")
    print("        INDRA-TOOL")
    print("        100 MENU 🎉")
    print("==============================")
    print("Dibuat oleh: Indra")
    print(f"Tanggal: {date.today()}")
    print("Dari menu 1 sampe 100,")
    print("satu-satu, gak berhenti.")
    print("Papai keren 🔥")

def hitung_ppn():
    print("\n=== HITUNG PPN ===")
    harga = float(input("Harga sebelum pajak (Rp): "))
    ppn = harga * 11 / 100
    print(f"PPN 11%: Rp{ppn:,.0f}".replace(",", "."))
    print(f"Total bayar: Rp{harga+ppn:,.0f}".replace(",", "."))
