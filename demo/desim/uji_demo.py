"""Uji otomatis demo tanpa GUI: meniru server DESim, menekan tombol,
lalu membandingkan angka di 7-segment dengan jam laptop.
Jalankan sim/run_compile.bat dulu, dan tutup DESim (port 54321 dipakai)."""
import os, re, socket, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
SEG = {0x3F: "0", 0x06: "1", 0x5B: "2", 0x4F: "3", 0x66: "4", 0x6D: "5", 0x7D: "6",
       0x07: "7", 0x7F: "8", 0x6F: "9", 0x40: "-", 0x79: "E", 0x50: "r", 0x00: " "}
TOLERANSI_MS = 20

srv = socket.socket()
srv.bind(("127.0.0.1", 54321)); srv.listen(1); srv.settimeout(20)
sim = subprocess.Popen(["cmd", "/c", os.path.join(HERE, "sim", "run_sim.bat")],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
c, _ = srv.accept()
c.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
buf, led, layar, gagal = b"", "0" * 10, "", 0

def baca(batas, syarat):
    """Baca sinyal sampai syarat terpenuhi; kembalikan waktu kejadian atau None."""
    global buf, led, layar
    akhir = time.perf_counter() + batas
    while True:
        while b"\n" in buf:
            b, buf = buf.split(b"\n", 1)
            b = b.decode()
            if b[0] == "l": led = b[1:]
            if b[0] == "h":
                v = [127 - int(b[1 + 2*i:3 + 2*i], 16) for i in range(3)]
                layar = "".join(SEG.get(x, "?") for x in reversed(v))
        if syarat(): return time.perf_counter()
        sisa = akhir - time.perf_counter()
        if sisa <= 0: return None
        c.settimeout(sisa)
        try: d = c.recv(4096)
        except socket.timeout: return None
        if not d: raise SystemExit("koneksi simulator putus")
        buf += d

def tombol(k, v): c.sendall(f"KEY {k} {v}".ljust(12).encode() + b"\r\n")
def klik(k): tombol(k, 0); time.sleep(0.05); tombol(k, 1); time.sleep(0.05)
def cek(nama, ok, info=""):
    global gagal
    gagal += not ok
    print(f"{'PASS' if ok else 'GAGAL'}  {nama}  {info}", flush=True)

GO, FOUL = (lambda: led[2:] == "1" * 8), (lambda: led[:2] == "11")
cek("layar awal '---'", baca(5, lambda: layar == "---") is not None, repr(layar))

for tunggu in (150, 250, 400, 700):
    klik(1); t0 = time.perf_counter()
    go = baca(6, GO)
    cek("jeda acak 2,0-4,1 detik", go and 1.9 < go - t0 + 0.1 < 4.2, f"{(go - t0 + 0.1):.2f} s")
    time.sleep(tunggu / 1000)
    tombol(2, 0); nyata = (time.perf_counter() - go) * 1000
    baca(2, lambda: layar.isdigit()); tombol(2, 1); time.sleep(0.05)
    cek("waktu reaksi", layar.isdigit() and abs(int(layar) - nyata) <= TOLERANSI_MS,
        f"layar {layar} ms, jam laptop {nyata:.1f} ms")

klik(1); time.sleep(0.5); klik(2)
cek("curi start -> Err dan FOUL", baca(2, lambda: FOUL() and layar == "Err") is not None, repr(layar))
klik(1); baca(6, GO)
cek("tidak menekan -> berhenti di 999", baca(3, lambda: layar == "999") is not None, repr(layar))
klik(0)
cek("RESET -> kembali '---'", baca(2, lambda: layar == "---") is not None, repr(layar))

c.sendall(b"end\r\n"); log = sim.communicate(timeout=20)[0]
print(re.findall(r"Selesai:.*", log) or log[-800:])
print("HASIL:", "SEMUA PASS" if not gagal else f"{gagal} GAGAL"); sys.exit(bool(gagal))
