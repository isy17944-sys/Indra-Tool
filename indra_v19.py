import os
from jaringan import *
from website import *
from sandi import *
from alat import *
from target import *

def pause():
    input("\nTekan Enter buat balik ke menu...")

def banner():
    os.system('clear')
    print("\033[92m" + r"""
  ___ _   _ ____  ____      _
 |_ _| \ | |  _ \|  _ \    / \
  | ||  \| | | | | |_) |  / _ \
  | || |\  | |_| |  _ <  / ___ \
 |___|_| \_|____/|_| \_\/_/   \_\
      === INDRA-TOOL v19 ===
""" + "\033[0m")

while True:
    banner()
    for nomor, nama in [("1","Cek Link"),("2","Cek IP Domain"),("3","Whois Domain"),("4","Cek Username Pengguna"),("5","Scan Port Nmap"),("6","Ping Domain"),("7","Cek Password"),("8","Cek Keamanan Website"),("9","Cek DNS Email"),("10","Cek Redirect Link"),("11","Cek Umur Domain"),("12","Cek Subdomain"),("13","Cek File Mencurigakan"),("14","Laporan Keamanan Lengkap"),("15","Cek Hash File"),("16","Pemburu Sandi"),("17","Cek SSL Website"),("18","Cek Lokasi IP"),("19","Cek Header Website"),("20","Cek Robots.txt"),("21","Cek Teknologi Website"),("22","Cek IP Publik Saya"),("23","DNS Lookup Lengkap"),("24","Cek HTTP Method"),("25","Traceroute Domain"),("26","Cek Kecepatan Website"),("27","Encode/Decode Base64"),("28","Generate Password Kuat"),("29","Hash Teks"),("30","Cek URL Mencurigakan"),("31","Kalkulator Subnet IP"),("32","Scan Port Manual"),("33","Caesar Cipher"),("34","Cek Jenis IP"),("35","Reverse DNS"),("36","Cek Email Valid"),("37","Laporan Target (Class)"),("38","Lihat Riwayat Laporan"),("39","Lihat Riwayat SQLite"),("40","Cek Lokasi IP API"),("41","Cek Cuaca Pematangsiantar"),("42","Cek Gempa Indonesia"),("43","Cek Kurs Dolar"),("44","Cek Harga Emas"),("45","Cek Harga Bitcoin"),("46","Cek Jadwal Sholat"),("47","Cek Info Kota"),("48","Tebak Umur dari Nama"),("49","Tebak Gender dari Nama"),("50","Fakta Hari Ini"),("51","Cek Statistik GitHub"),("52","Lowongan Kerja Remote"),("53","Kalkulator Target Tabungan"),("54","Info Hari Libur Indonesia"),("55","Terjemah Indonesia-Inggris"),("56","Bikin QR Code"),("57","Hitung Umur Detail"),("58","Cek Password Bocor"),("59","Bikin Password Mudah Diingat"),("60","Hitung Hari Menuju Target"),("61","Bongkar Link Pendek"),("62","Backup Tool Otomatis"),("63","Cek Website Down"),("64","Cek Kecepatan Internet"),("65","Bikin Link WA Jualan"),("66","Catatan Hutang Piutang"),("67","Hitung Untung Jualan"),("68","Buku Kas Harian"),("69","Daftar Tugas"),("70","Ringkasan Papai"),("71","Cek Operator Nomor HP"),("72","Hitung Diskon"),("73","Rupiah Jadi Terbilang"),("74","Bagi Tagihan Patungan"),("75","Konversi Satuan"),("76","Cek Plat Nomor Daerah"),("77","Hitung Cicilan Bulanan"),("78","Hitung Gaji"),("79","Hitung BBM"),("80","Nomor Penting"),("81","Stok Barang"),("82","Daftar Belanja"),("83","Hitung Luas"),("84","Hitung Zakat"),("0","Keluar")]:
        print(f"\033[96m{nomor}.\033[0m {nama}")
    pilih = input("Pilih: ").strip()
    if pilih == "0":
        print("Dadah, tool ditutup"); break
    elif pilih == "1": cek_link()
    elif pilih == "2": cek_ip()
    elif pilih == "3": whois_domain()
    elif pilih == "4": cek_username()
    elif pilih == "5": scan_port()
    elif pilih == "6": ping_domain()
    elif pilih == "7": cek_password()
    elif pilih == "8": cek_keamanan()
    elif pilih == "9": cek_dns_email()
    elif pilih == "10": cek_redirect()
    elif pilih == "11": cek_umur_domain()
    elif pilih == "12": cek_subdomain()
    elif pilih == "13": cek_file_mencurigakan()
    elif pilih == "14": laporan_keamanan()
    elif pilih == "15": cek_hash_file()
    elif pilih == "16": pemburu_sandi()
    elif pilih == "17": cek_ssl()
    elif pilih == "18": cek_lokasi_ip()
    elif pilih == "19": cek_header()
    elif pilih == "20": cek_robots()
    elif pilih == "21": cek_teknologi()
    elif pilih == "22": cek_ip_publik()
    elif pilih == "23": dns_lookup()
    elif pilih == "24": cek_http_method()
    elif pilih == "25": traceroute_domain()
    elif pilih == "26": cek_kecepatan()
    elif pilih == "27": base64_tool()
    elif pilih == "28": generate_password()
    elif pilih == "29": hash_teks()
    elif pilih == "30": cek_url_mencurigakan()
    elif pilih == "31": kalkulator_subnet()
    elif pilih == "32": scan_port_manual()
    elif pilih == "33": caesar_cipher()
    elif pilih == "34": cek_jenis_ip()
    elif pilih == "35": reverse_dns()
    elif pilih == "36": cek_email()
    elif pilih == "37": laporan_target()
    elif pilih == "38": lihat_riwayat()
    elif pilih == "39": lihat_sqlite()
    elif pilih == "40": cek_lokasi_api()
    elif pilih == "41": cek_cuaca()
    elif pilih == "42": cek_gempa()
    elif pilih == "43": cek_kurs()
    elif pilih == "44": cek_emas()
    elif pilih == "45": cek_bitcoin()
    elif pilih == "46": cek_sholat()
    elif pilih == "47": cek_kota()
    elif pilih == "48": tebak_umur()
    elif pilih == "49": tebak_gender()
    elif pilih == "50": fakta_hari_ini()
    elif pilih == "51": cek_github()
    elif pilih == "52": lowongan_remote()
    elif pilih == "53": kalkulator_tabungan()
    elif pilih == "54": info_libur()
    elif pilih == "55": terjemah()
    elif pilih == "56": bikin_qr()
    elif pilih == "57": hitung_umur()
    elif pilih == "58": cek_password_bocor()
    elif pilih == "59": bikin_passphrase()
    elif pilih == "60": hitung_hari_target()
    elif pilih == "61": bongkar_link_pendek()
    elif pilih == "62": backup_tool()
    elif pilih == "63": cek_website_down()
    elif pilih == "64": cek_kecepatan_internet()
    elif pilih == "65": bikin_link_wa()
    elif pilih == "66": catat_hutang()
    elif pilih == "67": hitung_untung_jualan()
    elif pilih == "68": buku_kas()
    elif pilih == "69": daftar_tugas()
    elif pilih == "70": ringkasan_papai()
    elif pilih == "71": cek_operator()
    elif pilih == "72": hitung_diskon()
    elif pilih == "73": rupiah_terbilang()
    elif pilih == "74": bagi_tagihan()
    elif pilih == "75": konversi_satuan()
    elif pilih == "76": cek_plat()
    elif pilih == "77": hitung_cicilan()
    elif pilih == "78": hitung_gaji()
    elif pilih == "79": hitung_bbm()
    elif pilih == "80": nomor_penting()
    elif pilih == "81": stok_barang()
    elif pilih == "82": daftar_belanja()
    elif pilih == "83": hitung_luas()
    elif pilih == "84": hitung_zakat()
    else: print("Pilihan salah")
    pause()
