# Dokumentasi FPGA dan Perbandingan dengan ASIC

## 1. Implementasi FPGA

Target Basys-3 (Artix-7 `xc7a35tcpg236-1`, speed grade -1), Vivado 2025.2.

```bash
vivado -mode batch -source fpga/build.tcl
```

Board fisik tidak tersedia. Hasil di bawah berasal dari rancangan yang sudah selesai di-*place* dan di-*route*, tetapi **bitstream belum pernah dijalankan di board**.

| Kontrol | Fungsi |
|---|---|
| Tombol tengah (`btnC`) | START |
| Tombol atas (`btnU`) | REACT |
| Tombol bawah (`btnD`) | RESET |
| 8 LED kanan | GO |
| 4 LED kiri | FOUL |
| 3 digit kanan 7-segment | Hasil dalam ms, `---`, atau `Err` |

MMCM mengubah 100 MHz dari board menjadi 50 MHz, sama dengan target ASIC. File RTL core tidak diubah sama sekali.

## 2. Hasil Vivado

| Butir | Core | Seluruh rancangan |
|---|---|---|
| LUT | 113 | 122 (0,59%) |
| Flip-flop | 106 | 126 (0,30%) |
| Block RAM, DSP | 0 | 0 |

| Butir | Nilai |
|---|---|
| Setup slack terburuk (WNS) | +13,913 ns |
| Hold slack terburuk (WHS) | +0,174 ns |
| Fmax | 1 / (20 - 13,913) = **164 MHz** |
| DRC Vivado | 0 temuan |
| Daya total di chip | 0,184 W |

Peringatan Vivado hanya menyebut pin yang memang sengaja diberi nilai tetap: digit paling kiri, titik desimal, dan 4 LED tengah.

**Mengapa core memakai 106 flip-flop, bukan 96?** Setelah sintesis jumlahnya tepat 96. Pada `opt_design`, Vivado menggandakan register LED karena wrapper menyambungkannya ke banyak pin: `led_go_reg` ke 8 LED (7 salinan) dan `led_foul_reg` ke 4 LED (3 salinan). Totalnya 10 salinan berakhiran `_lopt_replica`.

## 3. Perbandingan

| Metrik | FPGA Basys-3 | ASIC Sky130 |
|---|---|---|
| Proses | 28 nm | 130 nm |
| Logika core | 113 LUT | 367 gerbang logika, ditambah buffer dan sel clock |
| Flip-flop core | 106 | 98 |
| Clock maksimum, corner lambat | 164 MHz | 138 MHz |
| Clock maksimum, corner tipikal | tidak dilaporkan | 273 MHz |
| Slack pada 50 MHz, corner lambat | +13,91 ns | +12,77 ns |
| Luas | Memakai fabric yang sudah jadi | 115,59 x 126,31 um |
| Daya | 184 mW, seluruh chip | 0,474 mW, core saja |
| Berkas hasil | `reaction_timer.bit` | `reaction_core.gds` |
| Mengubah rancangan | Sintesis ulang, hitungan menit | Fabrikasi ulang |

## 4. Analisis

**Kecepatan.** Di corner lambat keduanya berdekatan, padahal FPGA memakai proses 28 nm. Keuntungan transistor yang lebih kecil habis di routing: 77% waktu jalur kritis FPGA adalah kawat dan hanya 23% logika. Pada ASIC, jalur kritisnya justru terbebani buffer perbaikan slew. Kedua angka juga bukan batas mutlak, karena kedua alat berhenti mengoptimalkan setelah 50 MHz terpenuhi.

**Jalur kritis.** Kedua alat menunjuk bagian yang sama, yaitu interaksi pembagi clock dan penghitung BCD:

| | Dari | Ke |
|---|---|---|
| ASIC | `u_tick.cnt[7]` | `tens[2]` |
| FPGA | `u_bcd/tens_reg[3]` | `u_tick/cnt_reg[15]` |

Di ASIC, `tick` menaikkan digit puluhan. Di FPGA arahnya terbalik: digit puluhan ikut menentukan `at_max`, lalu FSM, lalu pengosongan pembagi clock. FPGA melewatinya hanya dalam 4 tingkat LUT, karena satu LUT6 menampung fungsi 6 masukan.

**Flip-flop.** RTL punya 96 bit register. Yosys memilih FSM one-hot (5 bit) sehingga menjadi 98. Vivado mempertahankan FSM 3 bit, lalu menambah 10 salinan register LED sehingga menjadi 106.

**Daya.** Angka total tidak bisa dibandingkan langsung. Dari 184 mW di FPGA, 106 mW dipakai MMCM, 72 mW daya statis chip, dan 5 mW I/O. Clock, logika, dan sinyal masing-masing di bawah 1 mW. Yang bisa disimpulkan: di FPGA daya habis untuk infrastruktur chip yang tetap ada sekecil apa pun rancangannya, sedangkan ASIC hanya berisi yang diperlukan. Keduanya memakai perkiraan aktivitas sinyal, bukan rekaman simulasi.

**Kapan memilih yang mana.** Untuk prototipe dan jumlah sedikit, FPGA lebih masuk akal karena bisa diubah kapan saja tanpa biaya fabrikasi. ASIC unggul kalau dibuat massal atau memakai baterai. Fungsi seperti ini cocok sebagai blok kecil di dalam chip lain, bukan chip tersendiri.

## 5. Yang belum dilakukan

- Bitstream belum dijalankan di board fisik. Demo RTL di DESim ada di [06-demo-desim.md](06-demo-desim.md).
- Wrapper `basys3_top` sudah disimulasikan lewat pin board (`bukti/uji-wrapper.log`), tetapi jedanya dipendekkan dari testbench.

Laporan asli Vivado ada di `fpga/hasil/`.
