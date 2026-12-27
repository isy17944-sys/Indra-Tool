import hashlib
import os, socket, re, ssl, urllib.request, urllib.error
from urllib.parse import urlparse
import datetime, base64, random, string, ipaddress, json, time

def pause():
    input("\nTekan Enter buat balik ke menu...")

def cek_password():
    import getpass, math
    pw = getpass.getpass("Password contoh (tidak kelihatan pas diketik): ")
    if not pw:
        print("[-] Password kosong")
        return

    skor = 0
    tips = []

    # panjang itu paling penting
    if len(pw) >= 16: skor += 40
    elif len(pw) >= 12: skor += 30
    elif len(pw) >= 8: skor += 15
    else:
        tips.append("Terlalu pendek, minimal 12 karakter, ideal 16+")

    jenis = sum([
        bool(re.search(r"[a-z]", pw)),
        bool(re.search(r"[A-Z]", pw)),
        bool(re.search(r"[0-9]", pw)),
        bool(re.search(r"[^A-Za-z0-9]", pw)),
    ])
    skor += jenis * 10
    if jenis < 3:
        tips.append("Campur huruf besar, kecil, angka, simbol")

    rendah = pw.lower()
    umum = ["password","123456","12345","qwerty","admin","indra",
            "sayang","cinta","indonesia","123123","111111","abc123"]
    for kata in umum:
        if kata in rendah:
            skor -= 25
            tips.append(f"Ada kata/pola umum '{kata}', gampang ditebak")
            break

    if re.search(r"(123|234|345|456|567|678|789|abc|qwerty)", rendah):
        skor -= 15
        tips.append("Ada urutan 123/abc/qwerty, hindari pola berurutan")

    if re.search(r"(.)\1\1", pw):
        skor -= 10
        tips.append("Ada karakter berulang 3x, hindari aaa/111")

    skor = max(0, min(100, skor))
    if skor >= 80: label = "Kuat banget!"
    elif skor >= 60: label = "Kuat"
    elif skor >= 40: label = "Sedang, masih bisa ditebak"
    else: label = "Lemah, jangan dipakai!"

    print(f"Panjang: {len(pw)} karakter")
    print(f"Skor: {skor}/100 - {label}")
    for t in tips:
        print("[-]", t)
    if not tips:
        print("[+] Bagus, tidak ada pola lemah yang ketemu")
    print("[!] Ini cuma contoh, jangan cek password asli di tool mana pun")

def cek_file_mencurigakan():
    folder = input("Folder yang dicek (Enter = folder ini): ").strip() or "."
    bahaya = [".exe", ".apk", ".sh", ".zip", ".bat"]
    nemu = []
    print("=" * 35)
    print("   CEK FILE MENCURIGAKAN")
    print("=" * 35)
    for nama in os.listdir(folder):
        if os.path.isfile(os.path.join(folder, nama)):
            if os.path.splitext(nama)[1].lower() in bahaya:
                nemu.append(nama)
                print("BAHAYA :", nama)
    print("STATUS:", "ADA " + str(len(nemu)) + " FILE MENCURIGAKAN!" if nemu else "AMAN, tidak ada file mencurigakan")
    print("=" * 35)

def cek_hash_file():
    nama = input("Nama file: ").strip()
    if not os.path.isfile(nama):
        print("File tidak ditemukan:", nama)
        return
    h = hashlib.sha256()
    with open(nama, "rb") as f:
        while True:
            data = f.read(4096)
            if not data:
                break
            h.update(data)
    print("=" * 35)
    print("   CEK HASH FILE")
    print("=" * 35)
    print("File :", nama)
    print("Ukuran :", os.path.getsize(nama), "byte")
    print("SHA256 :")
    print(h.hexdigest())
    print("=" * 35)

def pemburu_sandi():
    print("=" * 35)
    print("   PEMBURU SANDI")
    print("=" * 35)
    t = input("Hash SHA256: ").strip().lower()
    print("1. PIN 6 angka")
    print("2. Sandi kata + variasi")
    mode = input("Pilih mode: ").strip()
    coba = 0
    if mode == "1":
        for i in range(1000000):
            pin = f"{i:06d}"
            coba += 1
            if hashlib.sha256(pin.encode()).hexdigest() == t:
                print("Ketemu! PIN:", pin)
                print("Percobaan:", coba, "kali")
                return
    elif mode == "2":
        kata = ["indra","papai","mamai","mami","hani","indri","cinta","sayang","indonesia","termux","hacker","password","admin","rahasia","garuda","merdeka","metaai"]
        for k in kata:
            for v in [k, k.capitalize(), k.upper(), k+"123", k+"1234", k+"2026", k+"1", k+"!"]:
                coba += 1
                if hashlib.sha256(v.encode()).hexdigest() == t:
                    print("Ketemu! Sandi:", v)
                    print("Percobaan:", coba, "kali")
                    return
    print("Nggak ketemu papai")

def generate_password():
    import secrets, string
    teks=input("Panjang password (contoh: 16): ").strip()
    panjang=int(teks) if teks.isdigit() else 16
    bahan=string.ascii_letters+string.digits+"!@#$%^&*"
    hasil="".join(secrets.choice(bahan) for _ in range(panjang))
    print("Password kuat papai:", hasil)

def hash_teks():
    import hashlib
    teks=input("Masukin teks: ")
    data=teks.encode()
    print("MD5    :", hashlib.md5(data).hexdigest())
    print("SHA1   :", hashlib.sha1(data).hexdigest())
    print("SHA256 :", hashlib.sha256(data).hexdigest())

def cek_password_bocor():
    import getpass
    try:
        sandi = getpass.getpass("Ketik password (tidak kelihatan): ")
        if not sandi:
            print("Passwordnya kosong papai.")
            return
        hash_sandi = hashlib.sha1(sandi.encode()).hexdigest().upper()
        awal, sisa = hash_sandi[:5], hash_sandi[5:]
        url = "https://api.pwnedpasswords.com/range/" + awal
        req = urllib.request.Request(url, headers={"User-Agent": "IndraTool"})
        data = urllib.request.urlopen(req, timeout=10).read().decode()
        for baris in data.splitlines():
            akhir, jumlah = baris.split(":")
            if akhir == sisa:
                print("BAHAYA papai! Password ini pernah bocor", jumlah, "kali.")
                print("Jangan dipakai lagi ya.")
                return
        print("AMAN papai, password ini tidak ditemukan di data bocor.")
    except Exception as e:
        print("Gagal cek password bocor:", e)
def generator_password():
    import secrets, string
    print("\n=== GENERATOR PASSWORD KUAT ===")
    try:
        panjang = int(input("Panjang password (contoh 16): "))
    except:
        panjang = 16
    if panjang < 8:
        panjang = 8
        print("Minimal 8 ya papai, mamai set ke 8")
    karakter = string.ascii_letters + string.digits + "!@#$%^&*"
    password = ''.join(secrets.choice(karakter) for _ in range(panjang))
    print(f"\nPassword kuat papai: {password}")
    print("Simpan baik-baik ya, jangan dikasih ke orang")
    input("\nTekan Enter buat balik ke menu...")

def bikin_passphrase():
    import secrets
    kata = ["Kuda","Biru","Lari","Bulan","Kopi","Hujan","Pohon","Bintang","Sungai","Api","Angin","Batu","Emas","Pagi","Malam","Laut","Gunung","Bunga","Kucing","Garuda"]
    print("\n=== BIKIN PASSWORD MUDAH DIINGAT ===")
    try:
        jumlah = int(input("Berapa kata? (contoh 4): "))
    except:
        jumlah = 4
    if jumlah < 3:
        jumlah = 3
    pilihan = [secrets.choice(kata) for _ in range(jumlah)]
    angka = secrets.randbelow(90) + 10
    password = "-".join(pilihan) + f"-{angka}!"
    print(f"\nPassword papai: {password}")
    print("Kuat tapi gampang dihafal kan?")
    input("\nTekan Enter buat balik ke menu...")
