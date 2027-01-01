# Dokumentasi Perancangan

## 1. Spesifikasi

| Butir | Nilai |
|---|---|
| Fungsi | Mengukur waktu antara LED GO menyala dan tombol REACT ditekan |
| Target clock | 50 MHz (periode 20 ns) |
| Resolusi dan rentang | 1 ms, 000 sampai 999 ms |
| Jeda acak | 2000 sampai 4047 ms |
| Debounce | Tepi pertama diterima langsung, lalu tombol dikunci sekitar 10 ms |
| Pin I/O core | 27 (4 masukan, 23 keluaran) |
| PDK | SkyWater Sky130A, pustaka `sky130_fd_sc_hd` |
| Prioritas PPA | Area, lalu daya. Kecepatan bukan kendala pada 50 MHz |

## 2. Diagram blok

```mermaid
flowchart LR
  START([btn_start]) --> B1[btn_cond START]
  REACT([btn_react]) --> B2[btn_cond REACT]
  subgraph Datapath
    TICK[tick_gen<br/>pulsa 1 ms]
    LFSR[lfsr16<br/>angka acak]
    DLY[penghitung jeda<br/>12 bit]
    BCD[bcd_counter3<br/>000-999]
    SEG[3x seg7]
    OUT[register keluaran]
  end
  FSM{{FSM<br/>5 state}}
  B1 -->|start_p| FSM
  B2 -->|react_p| FSM
  TICK --> B1 & B2 & DLY & BCD
  LFSR --> DLY
  DLY -->|jeda habis| FSM
  BCD -->|at_max| FSM
  FSM -->|begin_wait| DLY
  FSM -->|begin_go, count_en| BCD
  FSM -->|sejajarkan fase| TICK
  BCD --> SEG --> OUT
  FSM --> SEG
  FSM --> OUT --> PIN([LED dan 7-segment])
```

**Control path** adalah FSM. **Datapath** adalah pembagi clock, LFSR, penghitung jeda, penghitung BCD, dan dekoder tampilan.

## 3. State diagram

```mermaid
stateDiagram-v2
  [*] --> S_IDLE: reset
  S_IDLE --> S_WAIT: START
  S_WAIT --> S_FOUL: REACT (terlalu cepat)
  S_WAIT --> S_GO: jeda habis
  S_GO --> S_RESULT: REACT atau 999 ms
  S_RESULT --> S_WAIT: START
  S_FOUL --> S_WAIT: START
```

| State | Tampilan | LED GO | LED FOUL | Masukan yang diabaikan |
|---|---|---|---|---|
| `S_IDLE` | `---` | mati | mati | REACT |
| `S_WAIT` | padam | mati | mati | START |
| `S_GO` | padam | menyala | mati | START |
| `S_RESULT` | waktu dalam ms | mati | mati | REACT |
| `S_FOUL` | `Err` | mati | menyala | REACT |

Kalau REACT diterima pada siklus yang sama dengan habisnya jeda, REACT yang menang dan hasilnya `S_FOUL`.

## 4. Antarmuka core `reaction_core`

| Port | Arah | Lebar | Keterangan |
|---|---|---|---|
| `clk` | input | 1 | Clock 50 MHz |
| `rst_n` | input | 1 | Reset asinkron, aktif rendah |
| `btn_start`, `btn_react` | input | 1 | Tombol asinkron, aktif tinggi |
| `led_go`, `led_foul` | output | 1 | Indikator, aktif tinggi |
| `seg_hundreds`, `seg_tens`, `seg_ones` | output | 7 | 7-segment `{g,f,e,d,c,b,a}`, aktif tinggi |

| Parameter | Bawaan | Keterangan |
|---|---|---|
| `CLKS_PER_MS` | 50000 | Siklus clock per milidetik |
| `LOCK_MS` | 10 | Lama kunci debounce dalam tick |

## 5. Antarmuka wrapper `basys3_top`

| Port | Arah | Lebar | Keterangan |
|---|---|---|---|
| `clk_100m` | input | 1 | Osilator board 100 MHz |
| `btn_c`, `btn_u`, `btn_d` | input | 1 | START, REACT, RESET |
| `led` | output | 16 | 8 LED kanan = GO, 4 LED kiri = FOUL |
| `seg`, `dp`, `an` | output | 7, 1, 4 | 7-segment board, aktif rendah |

MMCM, BUFG, sinkronisasi reset, dan multipleks 7-segment hanya ada di wrapper. Core tidak memuat primitif vendor.

## 6. Keputusan rancangan

- **LFSR berputar setiap clock.** Nilainya diambil saat START ditekan, sehingga waktu tekan manusia yang menentukan jeda. Polinomialnya x^16 + x^14 + x^13 + x^11 + 1.
- **Debounce menerima tepi pertama.** Debounce biasa menunggu tombol stabil dan menambah belasan ms ke hasil. Cara ini hanya menambah beberapa siklus clock.
- **Fase tick disejajarkan ulang saat masuk GO.** Tanpa ini, hasil bisa meleset sampai 1 ms.
- **Pencacah langsung dalam BCD.** Tidak perlu pembagi untuk mengubah biner ke desimal.
- **Semua keluaran diregister**, sehingga LED dan 7-segment bebas glitch.

## 7. Batasan

- Hasil dibulatkan ke bawah ke milidetik, dan waktu di atas 999 ms ditampilkan 999.
- Kalau 7-segment dimultipleks atau LED punya waktu nyala sendiri, keterlambatannya ikut terukur.
- `rst_n` harus dilepas sinkron terhadap clock. Di FPGA hal ini ditangani wrapper.
