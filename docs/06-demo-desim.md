# Dokumentasi Demo di DESim

DESim adalah emulator board DE1-SoC dari FPGAcademy, yang disebut di PDF tugas sebagai pengganti board. Rancangan sudah dijalankan di DESim pada 31 Desember 2026.

![Empat keadaan alat di DESim](bukti/31-desim-empat-keadaan.png)

## 1. Cara menjalankan

1. Jalankan `demo/desim/pasang_ke_desim.bat` (sekali saja, atau setiap kali RTL berubah).
2. Buka `demo/desim/buka_desim.bat`.
3. **Open Project**, pilih `demos` lalu `reaction_timer`, tekan **Select Folder**.
4. **Compile Testbench**, tunggu sekitar 15 detik sampai muncul `Compilation successful`.
5. **Start Simulation**, tunggu sampai layar menampilkan `---`.

| Kontrol DESim | Fungsi |
|---|---|
| Push button 0 | RESET |
| Push button 1 | START |
| Push button 2 | REACT |
| 8 LED kanan | GO |
| 2 LED kiri | FOUL |
| 3 digit kanan | `---`, waktu dalam ms, atau `Err` |

**Tombol di DESim adalah kotak centang.** Klik pertama berarti ditekan (centang hilang), klik kedua berarti dilepas. Jadi START perlu dua klik. Untuk REACT, waktu tercatat pada klik pertama; klik sekali lagi sebelum ronde berikutnya.

### Video demo

[`fpga/demo-desim.mp4`](../fpga/demo-desim.mp4) merekam enam putaran pada kecepatan asli, direkam 2 Januari 2027. Tombol ditekan otomatis lewat skrip, jadi angkanya bukan waktu reaksi orang.

| Putaran | Yang terjadi | Layar |
|---|---|---|
| 1 | REACT ditekan setelah GO | 642 |
| 2 | REACT mendahului GO | Err |
| 3 | Terlambat, batas waktu tercapai | 999 |
| 4 | REACT ditekan setelah GO | 441 |
| 5 | REACT ditekan sekitar 1 detik setelah START | Err |
| 6 | REACT tidak ditekan, lalu RESET | 999, lalu `---` |

## 2. Simulator yang dipakai

DESim hanya tampilan; perhitungannya dilakukan simulator HDL. Bawaannya memakai ModelSim atau Questa. Lisensi Questa di laptop ini **habis pada 7 Januari 2026**, sehingga simulatornya diganti XSim dari Vivado 2025.2.

```
DESim (asli)  <-- teks, 127.0.0.1:54321 -->  desim_dpi.c  <-- DPI-C -->  tb.sv, top.sv, reaction_core
```

| Berkas | Isi |
|---|---|
| `top.sv` | Wrapper gaya DE1-SoC: membalik polaritas tombol dan 7-segment, sinkronisasi reset |
| `tb/tb.sv` | Membuat clock dan memanggil jembatan setiap 1 ms |
| `dpi/desim_dpi.c` | Jembatan ke DESim, buatan sendiri |
| `sim/*.bat` | Skrip yang dipanggil tombol di DESim |

Program DESim tidak diubah, dan **RTL core sama persis** dengan yang dipakai di Basys-3 dan ASIC.

## 3. Mengapa waktunya bisa dipercaya

Simulasi tidak otomatis berjalan secepat waktu nyata, padahal alat ini mengukur milidetik. Karena itu:

- `CLKS_PER_MS` diatur 50, bukan 50.000, agar simulator sanggup mengejar waktu nyata. Satu milidetik alat tetap berisi satu `tick`.
- Setiap 1 ms simulasi, jembatan membandingkan waktu simulasi dengan jam laptop dan menahan simulasi bila terlalu cepat.

Berdasarkan pembacaan kode sumbernya, pengatur waktu bawaan DESim memakai pencacah 32-bit yang meluap setelah sekitar 43 detik, sehingga kurang cocok untuk alat ini. Perilaku itu tidak diuji langsung karena Questa tidak bisa berjalan.

`demo/desim/uji_demo.py` meniru DESim, menekan tombol setelah selang tertentu, lalu membandingkan angka di layar dengan jam laptop:

```
PASS  layar awal '---'  '---'
PASS  jeda acak 2,0-4,1 detik  3.07 s
PASS  waktu reaksi  layar 151 ms, jam laptop 150.5 ms
PASS  jeda acak 2,0-4,1 detik  3.11 s
PASS  waktu reaksi  layar 251 ms, jam laptop 250.3 ms
PASS  jeda acak 2,0-4,1 detik  2.08 s
PASS  waktu reaksi  layar 400 ms, jam laptop 400.7 ms
PASS  jeda acak 2,0-4,1 detik  2.33 s
PASS  waktu reaksi  layar 701 ms, jam laptop 700.8 ms
PASS  curi start -> Err dan FOUL  'Err'
PASS  tidak menekan -> berhenti di 999  '999'
PASS  RESET -> kembali '---'  '---'
['Selesai: 17898 ms, keterlambatan terbesar 1.8 ms, terlambat >5 ms sebanyak 0 kali']
HASIL: SEMUA PASS
```

Hasil ini mengukur ketepatan rantai simulasi. Saat dimainkan orang, ada tambahan jeda dari mouse, layar, dan Windows yang tidak diukur, sehingga angkanya bisa lebih besar daripada di board.

## 4. Kendala yang ditemui

| Kendala | Penyebab | Penyelesaian |
|---|---|---|
| Questa gagal memulai simulasi | Lisensi habis | Diganti XSim |
| `Invalid path for DPI library` | Vivado di Windows menghasilkan pustaka `.a`, bukan `.dll` | Nama keluaran disesuaikan |
| `run_compile.bat is not recognized` | DESim dibuka dari terminal dengan `NoDefaultCurrentDirectoryInExePath` | `buka_desim.bat` mengosongkan variabel itu |

## 5. Batasan

- Ini simulasi fungsional RTL dengan `CLKS_PER_MS` = 50, bukan bitstream yang berjalan di FPGA.
- `basys3_top` (MMCM dan pemindai 7-segment) tidak ikut diuji di sini, karena DESim meniru DE1-SoC.
- Demo ini belum menggantikan pengujian di board fisik.
