# Pengukur Waktu Reaksi (FPGA dan ASIC Sky130)

Tugas Besar ACK3DAB3 Aplikasi Sistem Digital, kelas TK-48-02, 2026/2027.

Anggota: Andi Valent Frandira (101032300185) dan Muhammad Haiqal (101032300125).

| Folder | Isi | Status |
|---|---|---|
| `src/` | Core SystemVerilog, bebas primitif vendor | Selesai, lint bersih |
| `tb/` | Golden model Python dan testbench self-checking | 41 dari 41 skenario PASS, ditambah uji pada clock hardware |
| `librelane/` | `config.json` dan hasil run | GDS selesai, DRC 0, LVS cocok, timing terpenuhi |
| `fpga/` | Wrapper Basys-3, constraint, skrip dan hasil Vivado, [video demo di DESim](fpga/demo-desim.mp4) | Bitstream jadi, timing terpenuhi (Fmax 164 MHz), wrapper lolos simulasi, belum diuji di board |
| `demo/desim/` | Demo di emulator DESim | Berjalan, sudah diuji |
| `docs/` | Dokumentasi dan bukti | Selesai untuk tahap ini |
| `scripts/` | Skrip pemasangan, pembaca hasil, dan `uji-tambahan.sh` (clock hardware, wrapper, penyisipan kesalahan) | |

## Dokumentasi

1. [Instalasi](docs/01-instalasi.md)
2. [Perancangan](docs/02-perancangan.md)
3. [Verifikasi](docs/03-verifikasi.md)
4. [LibreLane dan analisis log](docs/04-librelane.md)
5. [FPGA dan perbandingan dengan ASIC](docs/05-fpga-vs-asic.md)
6. [Demo di DESim](docs/06-demo-desim.md)
7. [Laporan akhir](docs/laporan/Laporan-Tugas-Besar.docx), dibuat ulang dengan `buat_waveform.py`, `buat_diagram.py`, `buat_laporan.py`, lalu `render.ps1`
8. [Slide presentasi](docs/slide/Slide-Tugas-Besar.pdf)

Folder run LibreLane yang lengkap ada di `librelane/runs.tgz`: `awal` adalah run pertama dan `final` adalah run akhir. Basis data `.odb` tidak disertakan karena besar.

## Penggunaan AI

Proyek ini dikerjakan dengan bantuan AI, mencakup pembuatan kode, konfigurasi FPGA, DESim, dan LibreLane, pengujian, serta penyusunan draf laporan.
