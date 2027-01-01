# Dokumentasi RTL-to-GDSII dan Analisis Log

LibreLane 3.1.1, PDK Sky130A (`18519922...`), pustaka `sky130_fd_sc_hd`, target clock 50 MHz.
Angka di dokumen ini berasal dari run `final`, kecuali disebut lain. Corner tipikal = `nom_tt_025C_1v80`, corner lambat = `max_ss_100C_1v60`.

## 1. Menjalankan

```bash
cd ~/reaction-timer/librelane
nix-shell ~/librelane/shell.nix --run "librelane --run-tag final --condensed config.json"
```

Satu run memakan waktu sekitar 10 menit di VM ini. RTL yang diproses sama persis dengan yang disimulasikan; hanya `CLKS_PER_MS` yang berbeda (50000 di sini, 10 di simulasi utama; nilai 50000 diuji terpisah).

## 2. Signoff

| Pemeriksaan | Hasil |
|---|---|
| DRC (Magic, KLayout, router) | 0 pelanggaran |
| LVS | Cocok |
| Antenna | 0 pelanggaran |
| Setup dan hold, 9 corner | Terpenuhi, WNS 0 |
| Max slew, max cap | 0 pelanggaran |
| Max fanout | 1 pelanggaran, lihat bagian 8 |

![Layout GDS](bukti/20-layout-gds.png)

**Gambar 1.** Layout `reaction_core.gds`, dirender KLayout.

## 3. Yosys: sel apa yang paling banyak?

Hasil sintesis alur LibreLane: 523 sel, luas 5465 um2, dan 45% di antaranya flip-flop.

Rancangan memiliki 96 bit register, tetapi hasilnya 98 flip-flop. Yosys mengubah FSM 5 state dari 3 bit biner menjadi 5 bit one-hot, sehingga bertambah 2.

Alur LibreLane meratakan hierarki, jadi luas per modul dihitung dengan sintesis Yosys terpisah tanpa perataan. Totalnya (405 sel, 4300 um2) berbeda karena skrip optimasinya berbeda, tetapi perbandingannya tetap berguna.

| Modul | Jumlah | Sel per modul | Luas total (um2) | Porsi |
|---|---|---|---|---|
| `reaction_core` (FSM, jeda, register keluaran) | 1 | 149 | 1690 | 39% |
| `tick_gen` | 1 | 64 | 678 | 16% |
| `bcd_counter3` | 1 | 58 | 578 | 13% |
| `btn_cond` | 2 | 23 | 538 | 13% |
| `lfsr16` | 1 | 19 | 437 | 10% |
| `seg7` | 3 | 23 | 379 | 9% |

**Jawaban:** modul puncak paling besar, terutama karena penghitung jeda 12 bit dan 23 register keluaran. Flip-flop mendominasi luas karena satu `dfrtp_1` berukuran 25 um2, sekitar 7 kali gerbang `nand2_1`.

## 4. OpenSTA: jalur mana yang paling lama?

| Corner | Setup slack terburuk | Slack antar-register | Hold slack | Perkiraan clock maksimum |
|---|---|---|---|---|
| Tipikal | +14,33 ns | +16,34 ns | +0,32 ns | 273 MHz |
| Lambat | +12,77 ns | +12,77 ns | +0,88 ns | 138 MHz |
| Cepat (`min_ff_n40C_1v95`) | +14,82 ns | +17,63 ns | +0,11 ns | |

Clock maksimum dihitung dari 1 / (20 ns - slack antar-register). Ini perkiraan, karena alurnya dioptimalkan untuk 50 MHz.

**Jalur kritis antar-register** (sama di corner tipikal dan lambat):

`u_tick.cnt[7]` -> `nor4b` -> 4 buffer `clkdlybuf4s25` -> `and4` -> `buf_2` -> `nand3` -> `buf_2` -> `or4` -> `a21oi` -> `tens[2]`

Dalam bahasa RTL: pembagi clock dibandingkan dengan 49999, hasilnya menjadi `tick`, lalu `tick` menentukan apakah digit puluhan bertambah. Perbandingan 16 bit dan rambatan pembawa BCD terjadi dalam satu siklus.

**Jalur reset.** Di corner tipikal, slack terburuk justru milik jalur `rst_n` ke pin reset flip-flop. Penyebabnya asumsi input delay 4 ns ditambah pohon buffer untuk 98 flip-flop.

Kalau clock perlu lebih tinggi, `tick` cukup diregister. Itu memotong jalur kritis dengan tambahan satu flip-flop dan pergeseran satu siklus.

## 5. OpenROAD: apa yang menentukan luas?

| Butir | Nilai |
|---|---|
| Die | 115,59 x 126,31 um (14.600 um2) |
| Core | 10.793 um2 |
| Utilisasi akhir | 65,6% |
| Sel standar | 821, termasuk 140 sel tap |
| Panjang kawat | 11.683 um |
| Via | 4.412 |

**Jawaban:** luas ditentukan oleh **logika**. Pin hanya 27, dan routing selesai tanpa pelanggaran. Ukuran core mengikuti target utilisasi awal 50%, yang naik menjadi 65,6% setelah buffer dan pohon clock ditambahkan.

## 6. Daya

| Kelompok | Daya tipikal | Porsi |
|---|---|---|
| Jaringan clock | 0,241 mW | 50,8% |
| Flip-flop | 0,208 mW | 43,9% |
| Logika kombinasional | 0,025 mW | 5,3% |
| **Total** | **0,474 mW** | |

| Corner | Total |
|---|---|
| Lambat (`max_ss`) | 0,380 mW |
| Tipikal (`nom_tt`) | 0,474 mW |
| Cepat (`max_ff`) | 0,555 mW |

**Jawaban:** clock dan flip-flop memakai hampir 95% daya. Clock berdetak 50 juta kali per detik, sedangkan sebagian besar register hanya berubah sekali per milidetik atau lebih jarang. Daya bocor hanya 4,5 nW di corner tipikal (4,3 µW di corner lambat, sekitar 1%). Clock gating adalah cara paling efektif untuk menurunkannya.

Nilai ini memakai aktivitas sinyal bawaan OpenSTA, bukan rekaman simulasi. `power__total` di `metrics.json` (0,555 mW) adalah corner cepat, bukan tipikal.

## 7. Perbaikan dari run pertama

Run pertama lolos DRC, LVS, dan timing, tetapi punya 55 pelanggaran max slew di corner lambat: 0,84 ns dari batas 0,75 ns. Semuanya berasal dari lima net yang masing-masing digerakkan satu `buf_1` dengan 10 beban. Tiga parameter ditambahkan ke `config.json`:

```json
"DESIGN_REPAIR_MAX_SLEW_PCT": 40,
"RUN_POST_GRT_DESIGN_REPAIR": true,
"GRT_DESIGN_REPAIR_MAX_SLEW_PCT": 30
```

| Butir | Run `awal` | Run `final` |
|---|---|---|
| Pelanggaran slew | 55 | **0** |
| Sel standar | 785 | 821 |
| Luas sel | 6837 um2 | 7083 um2 (+3,6%) |
| Slack antar-register, corner lambat | +14,03 ns | +12,77 ns |
| Daya tipikal | 0,475 mW | 0,474 mW |

**Trade-off:** perbaikan slew menambah 36 sel dan memperlambat jalur kritis. Empat buffer tambahan menyumbang 2,26 ns di corner lambat, sekitar sepertiga jalur itu. Pada 50 MHz slack masih longgar, jadi pertukaran ini menguntungkan.

### Uji keterulangan

Konfigurasi akhir dijalankan sekali lagi dari awal pada 2 Januari 2027. Dari 367 metrik, hanya 9 yang berbeda, dan semuanya lama proses global routing. Netlist hasilnya sama persis.

## 8. Yang tersisa

- **Satu pelanggaran fanout** pada `clkbuf_0_clk`: 16 beban dari batas 10. Ini akar pohon clock, dibuat oleh tahap CTS, dan bebannya 16 buffer cabang. Slew dan kapasitansinya memenuhi batas, sehingga tidak memengaruhi fungsi.
- **Peringatan IR drop:** lokasi sumber daya tidak diberikan karena ini core, bukan chip lengkap. Penurunan terburuk yang dihitung 0,33 mV.
- **Belum dilakukan:** simulasi netlist hasil layout. Kesetaraan layout dengan netlist diperiksa LVS, tetapi fungsi netlist terhadap RTL belum disimulasikan ulang.

Berkas hasil ada di `librelane/hasil/`: GDS, netlist, `metrics.json`, dan laporan asli.
