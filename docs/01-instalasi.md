# Dokumentasi Instalasi Lingkungan Kerja

Proyek: Prototyping Pengukur Waktu Reaksi Manusia dengan Jeda Acak LFSR Berbasis FSM pada FPGA dan ASIC dengan PDK Sky130
Tanggal pengerjaan: 30 Desember 2026

## 1. Lingkungan

| Komponen | Keterangan |
|---|---|
| Laptop | AMD Ryzen 5 6600H, RAM 15,2 GB, Windows 11 |
| VirtualBox | 7.1.10 |
| VM | `Apsisdig_Frandira`, 4 CPU, RAM 7078 MB, disk maksimal 25 GB |
| Sistem operasi VM | Ubuntu 24.04.4 LTS, mode desktop (GUI) |
| Jaringan VM | NAT dan host-only |

## 2. Masalah: layar VM macet di logo Ubuntu

**Gejala.** Setelah dinyalakan, VM berhenti di logo Ubuntu. Sesi layar login sebenarnya aktif, tetapi gambarnya tidak berubah (`bukti/00-macet-kernel-7.0.png`).

**Yang dicoba**

| Percobaan | Hasil |
|---|---|
| Restart normal | Tetap macet |
| Memori video 16 MB menjadi 128 MB | Tetap macet |
| Boot dengan kernel 6.17.0-22 dari menu GRUB | Layar login muncul |

**Penyebab.** Log `dpkg` menunjukkan update otomatis Ubuntu memasang kernel 7.0.0-44 pada 29 Desember 2026 pukul 06.50. Kernel itu macet di VM ini, sedangkan kernel 6.17.0-22 berjalan normal.

**Solusi.** Kernel 6.17.0-22 dijadikan pilihan boot tetap di `/etc/default/grub.d/99-kernel-tubes.cfg`:

```bash
GRUB_DEFAULT="Advanced options for Ubuntu>Ubuntu, with Linux 6.17.0-22-generic"
```

Paket kernel itu juga ditandai `manual` supaya tidak terhapus oleh `autoremove`. Untuk membatalkan:

```bash
sudo rm /etc/default/grub.d/99-kernel-tubes.cfg && sudo update-grub
```

Memori video dibiarkan 128 MB.

## 3. Akses SSH

OpenSSH dipasang di VM dan satu kunci publik didaftarkan, sehingga perintah dapat dijalankan dari laptop:

```bash
sudo apt update && sudo apt install -y openssh-server
```

## 4. Alat simulasi dan Nix

Dipasang dengan satu skrip, `scripts/setup-librelane.sh`:

```bash
sudo bash ~/setup-librelane.sh
```

| Alat | Versi | Kegunaan |
|---|---|---|
| Icarus Verilog | 12.0 | Simulasi dan berkas VCD |
| Verilator | 5.020 | Lint dan simulasi cepat |
| GTKWave | 3.3.116 | Melihat waveform |
| Git | 2.43.0 | Mengunduh LibreLane |
| Nix | 2.35.4 | Mengelola alat LibreLane |

Nix dipasang dengan installer dan binary cache dari panduan resmi LibreLane. Log lengkap: `bukti/setup-librelane.log`.

## 5. LibreLane 3.1.1

```bash
git clone --branch 3.1.1 https://github.com/librelane/librelane ~/librelane
cd ~/librelane
nix-shell --run "librelane --version; yosys -V; klayout -v"
```

**Kendala.** Percobaan pertama memakai `git clone --depth 1` dan gagal dengan pesan `'/home/alvin/librelane' is a shallow Git repository, so 'revCount' is not available`. Nix memerlukan riwayat Git lengkap. Diperbaiki dengan:

```bash
git fetch --unshallow --tags
```

**Hasil.** Unduhan 1,1 GB (5,3 GB setelah dibuka), selesai dalam sekitar 10 menit.

| Alat | Versi |
|---|---|
| LibreLane | 3.1.1 |
| Yosys | 0.72 |
| KLayout | 0.30.14 |

## 6. PDK Sky130

LibreLane mengunduh PDK sendiri saat pertama dipakai. Pada koneksi lambat cara ini gagal.

**Kendala.** Tes bawaan berhenti setelah hampir 6 menit dengan `ReadTimeout` saat mengunduh `sky130_fd_sc_hvl`. Berkas lain yang sudah selesai ikut dibuang, sehingga percobaan ulang akan mulai dari nol.

**Solusi.** Delapan berkas PDK versi `18519922fbe66f4bb44388c662ab9bb1daa19f53` diunduh terpisah dari rilis resmi `fossi-foundation/ciel-releases` memakai `curl -C -`, yang bisa melanjutkan unduhan terputus. Setiap berkas dicocokkan dengan SHA-256 dari GitHub, lalu dipasang dengan Ciel lewat server lokal:

```bash
python3 -m http.server 8765 --bind 127.0.0.1 -d /tmp/cermin &
ciel enable --pdk-family sky130 --data-source static-web:http://127.0.0.1:8765 18519922fbe66f4bb44388c662ab9bb1daa19f53
```

Skripnya disimpan di `scripts/unduh-pdk.sh` dan `scripts/pipa-librelane.sh`.

**Hasil.** Kedelapan berkas cocok dengan SHA-256, PDK terpasang, dan tes bawaan LibreLane lolos (`SMOKE EXIT 0`) pada 30 Desember 2026 pukul 23.08. Ruang disk VM tersisa 3,6 GB setelah semuanya selesai.
