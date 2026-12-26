import socket, json, datetime, sqlite3



class Target:
    def __init__(self, domain):
        self.domain = domain
        self.ip = None


    def cek_ip(self):
        self.ip = socket.gethostbyname(self.domain)
        print("Domain:", self.domain)
        print("IP:", self.ip)

    def cek_port(self):
        for port in [80, 443]:
            s = socket.socket()
            s.settimeout(2)
            hasil = s.connect_ex((self.domain, port))
            print("Port", port, "TERBUKA" if hasil == 0 else "tertutup")
            s.close()


    def simpan_sqlite(self):
        db = sqlite3.connect("laporan.db")
        db.execute("CREATE TABLE IF NOT EXISTS laporan (domain TEXT, ip TEXT, tanggal TEXT)")
        db.execute("INSERT INTO laporan VALUES (?, ?, ?)", (self.domain, self.ip, str(datetime.datetime.now())))
        db.commit()
        total = db.execute("SELECT COUNT(*) FROM laporan").fetchone()[0]
        db.close()
        print("Kesimpen ke SQLite, total:", total)

    def simpan_json(self):
        data_baru = {"domain": self.domain, "ip": self.ip, "tanggal": str(datetime.datetime.now())}
        try:
            lama = json.load(open("laporan.json"))
            if not isinstance(lama, list):
                lama = [lama]
        except Exception:
            lama = []
        lama.append(data_baru)
        open("laporan.json", "w").write(json.dumps(lama, indent=2))
        print("Kesimpen, total riwayat:", len(lama))

def laporan_target():
    domain = input("Domain (contoh: google.com): ").strip()
    t = Target(domain)
    try:
        t.cek_ip()
        t.cek_port()
        t.simpan_json()
        t.simpan_sqlite()
    except Exception as e:
        print("Gagal:", e)

def lihat_riwayat():
    try:
        data = json.load(open("laporan.json"))
    except Exception:
        print("Belum ada riwayat")
        return
    print("Total riwayat:", len(data))
    for i, d in enumerate(data, 1):
        print(i, d["domain"], "->", d["ip"], "|", d["tanggal"][:19])

def lihat_sqlite():
    db = sqlite3.connect("laporan.db")
    db.execute("CREATE TABLE IF NOT EXISTS laporan (domain TEXT, ip TEXT, tanggal TEXT)")
    baris = db.execute("SELECT domain, ip, tanggal FROM laporan").fetchall()
    db.close()
    print("Total di SQLite:", len(baris))
    for i, (domain, ip, tanggal) in enumerate(baris, 1):
        print(i, domain, "->", ip, "|", tanggal[:19])
