# Dokumentasi Verifikasi Fungsional

## 1. Metode

`tb/golden_model.py` ditulis dari spesifikasi. LFSR dan pengondisi tombol mengikuti aturan yang sama dengan RTL, tetapi jeda dan waktu reaksi dihitung dari selisih cap waktu. Model menghasilkan stimulus dan harapan. `tb/tb_reaction_core.sv` membandingkan **semua keluaran di setiap siklus clock** dan mencetak PASS atau FAIL.

Simulasi memakai 10 siklus per ms supaya cepat. Logikanya sama, hanya parameter `CLKS_PER_MS` yang berbeda dari 50000.

```bash
make lint             # Verilator -Wall
make sim              # Icarus Verilog
make sim VCD=1        # sekaligus merekam build/reaction.vcd
make sim-fast         # testbench yang sama, dikompilasi Verilator
```

## 2. Hasil

| Pemeriksaan | Hasil |
|---|---|
| Lint `verilator -Wall` | Bersih |
| Skenario | 41 PASS, 0 FAIL |
| Siklus yang dibandingkan | 1.278.719, tanpa selisih |
| Transisi FSM | 6 dari 6 pasangan state tercakup |

| Kelompok skenario | Yang diuji |
|---|---|
| Dasar | Reset, putaran normal 215 ms |
| Curang | Menekan saat menunggu, dan tepat di siklus terakhir sebelum GO |
| Batas | 0, 1, 99, 100, 998, 999 ms tepat di tepi milidetik, dan batas waktu 999 ms |
| Tombol | Pantulan saat ditekan dan dilepas, tombol ditahan, tombol yang harus diabaikan |
| Reset | Reset di tengah GO |
| Acak | 20 putaran dengan waktu dan pantulan acak |

`S_GO -> S_RESULT` diuji untuk kedua penyebabnya, yaitu tombol REACT dan batas waktu.

## 3. Uji kualitas testbench

Satu bug disisipkan ke RTL setiap kali, lalu testbench dijalankan ulang.

| Bug yang disisipkan | Hasil |
|---|---|
| Curang hanya dikenali saat tick | Tertangkap |
| Batas waktu 999 ms dihapus | Tertangkap |
| Pembagi clock kurang 1 siklus | Tertangkap |
| Fase tick tidak disejajarkan saat GO | Tertangkap |
| Tap LFSR salah | Tertangkap |
| Debounce dimatikan | Awalnya **lolos**, lalu tertangkap setelah testbench diperbaiki |

Bug debounce lolos karena semua pantulan pada skenario awal terjadi saat FSM mengabaikan tombol itu. Pantulan baru berbahaya kalau tombol dilepas pada state yang memperhatikannya: REACT saat WAIT terbaca curang, dan START saat RESULT memulai putaran baru. Dua skenario ditambahkan, sehingga totalnya naik dari 39 menjadi 41.

Log: `bukti/uji-mutasi.log`, diulang dengan `bash scripts/uji-tambahan.sh mutasi`.

## 4. Uji tambahan

- **Clock hardware.** `tb/tb_clock_asli.sv` menjalankan satu putaran penuh dengan `CLKS_PER_MS` = 50.000. Jeda 2019 ms tepat 100.950.001 siklus dan layar menampilkan 215. Log: `bukti/uji-clock.log`.
- **Wrapper Basys-3.** `fpga/sim/tb_basys3_top.sv` menguji MMCM, reset, tombol, LED, dan 7-segment lewat pin board. Setelah MMCM terkunci dan periodenya diperiksa, clock diberikan testbench karena model MMCM sangat lambat; jedanya juga dipendekkan. Log: `bukti/uji-wrapper.log`.

## 5. Perbaikan selama verifikasi

Verilator memperingatkan 5 bit keluaran LFSR yang tidak dipakai. Port LFSR dipersempit menjadi 11 bit, dan lint menjadi bersih.

## 6. Bukti waveform

Digambar dari `bukti/reaction.vcd.gz` dengan `scripts/plot_wave.py`. Berkas VCD yang sama bisa dibuka di GTKWave.

![Putaran normal](bukti/10-wave-normal.png)

**Gambar 1.** START ditekan, FSM masuk WAIT selama 2960 ms, lalu GO. REACT menghentikan penghitung di 215. Tekanan REACT kedua diabaikan.

![Curang](bukti/11-wave-curang.png)

**Gambar 2.** REACT ditekan saat WAIT, sehingga FSM masuk FOUL dan `led_foul` menyala sampai START ditekan lagi.

![Detail REACT](bukti/12-wave-detail-react.png)

**Gambar 3.** Dari pin ke `react_p` hanya perlu dua tepi clock (sinkronisasi), paling lama 40 ns pada 50 MHz. State berpindah satu tepi kemudian (paling lama 60 ns), jauh di bawah resolusi 1 ms.

Log lengkap simulasi: `bukti/simulasi.log` (Icarus), `bukti/simulasi-verilator.log` (lint dan Verilator 5.020), dan `bukti/simulasi-xsim.log` (XSim 2025.2). Ketiganya memberi hasil yang sama. Waveform untuk semua kelompok skenario ada di `laporan/gambar/`.
