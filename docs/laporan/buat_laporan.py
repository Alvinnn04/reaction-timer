"""Menyusun laporan tugas besar. Jalankan dari folder docs/laporan:
    python buat_waveform.py && python buat_diagram.py && python buat_laporan.py
Angka uji dan tabel sel dibaca langsung dari hasil simulasi dan LibreLane."""
import json
import re
from ooxml import Doc

ROOT = "../.."
JUDUL = "Prototyping Pengukur Waktu Reaksi Manusia dengan Jeda Acak LFSR Berbasis Finite State Machine (FSM) pada FPGA dan ASIC dengan PDK Sky130"
G = "gambar/"
rd = lambda f: open(f"{ROOT}/{f}", encoding="utf8").read()
d = Doc()

# ====================================================================== depan
d.center("LAPORAN TUGAS BESAR", 28, True, 0, 60)
d.center("APLIKASI SISTEM DIGITAL (ACK3DAB3)", 24, True, 0, 500)
d.center(JUDUL.upper(), 28, True, 0, 500)
d.image(G + "logo-telkom.png", "Logo Telkom University", 4.2)
d.center("Disusun oleh:", 24, False, 700, 80)
d.center("Andi Valent Frandira (101032300185)", 24, True)
d.center("Muhammad Haiqal (101032300125)", 24, True, 0, 80)
d.center("Kelas TK-48-02", 24, False, 0, 300)
d.center("Dosen pengampu:", 24, False, 0, 40)
d.center("Fairuz Azmi, S.T., M.T.", 24, True, 0, 700)
d.center("PROGRAM STUDI S1 TEKNIK KOMPUTER", 24, True)
d.center("FAKULTAS TEKNIK ELEKTRO", 24, True)
d.center("UNIVERSITAS TELKOM", 24, True)
d.center("BANDUNG", 24, True)
d.center("2026/2027", 24, True)
d.section(footer=False)

d.h0("Anggota Tim dan Kontribusi")
d.raw_table(["Nama", "NIM", "Bagian yang menjadi tanggung jawab", "Porsi"], [
    ["Andi Valent Frandira", "101032300185", "Verifikasi RTL, implementasi ASIC dengan LibreLane, analisis PPA, dan perbandingan FPGA dengan ASIC", "50%"],
    ["Muhammad Haiqal", "101032300125", "Desain RTL, implementasi FPGA, demo di DESim, dan penyatuan laporan", "50%"]],
    [3.6, 3.0, 5.6, 1.8], center=(1, 3))
d.p("Porsi dihitung dari bobot komponen rubrik yang menjadi tanggung jawab setiap anggota. Rinciannya ada di Bab V.")
d.h0("Pernyataan Penggunaan AI")
d.p("Proyek ini dikerjakan dengan bantuan kecerdasan buatan (AI). Bantuannya mencakup pembuatan kode, konfigurasi FPGA, DESim, dan LibreLane, pengujian, serta penyusunan draf laporan ini.",
    "Angka dan gambar hasil di laporan ini berasal dari keluaran perangkat lunak yang benar-benar dijalankan. Tanggung jawab atas isi laporan berada pada penulis.")
d.h0("Daftar Isi")
d.toc('TOC \\o "1-3" \\t "Judul Depan,1,Sub Lampiran,2" \\h \\z')
d.h0("Daftar Gambar")
d.toc('TOC \\h \\z \\c "Gambar"')
d.h0("Daftar Tabel")
d.toc('TOC \\h \\z \\c "Tabel"')
d.section(fmt="lowerRoman", start=2)

# ====================================================================== BAB I
d.h1("Pendahuluan")
d.h2("Latar Belakang")
d.p("Waktu reaksi adalah selang antara munculnya rangsangan dan tanggapan seseorang terhadapnya. Besaran ini dipakai di olahraga, keselamatan berkendara, dan penelitian psikologi. Untuk rangsangan cahaya, waktu reaksi sederhana orang dewasa muda berada di kisaran 200 ms [1]. Karena yang diukur hanya ratusan milidetik, alat ukurnya harus punya resolusi 1 ms dan tidak boleh menambah keterlambatan yang berarti.",
    "Pengukuran dengan program di komputer sulit memenuhi syarat itu. Sistem operasi, papan ketik, dan layar masing-masing menambah jeda yang besarnya berubah-ubah. Rangkaian digital khusus tidak punya masalah tersebut, sebab setiap kejadian ditangani pada tepi clock yang waktunya pasti.",
    "Ada satu masalah lain, yaitu pemain yang menebak. Kalau jeda sebelum lampu menyala selalu sama, pemain bisa menekan tombol berdasarkan irama, bukan reaksi. Jeda harus acak, dan penekanan yang terlalu cepat harus dikenali sebagai kecurangan. Keduanya bisa dikerjakan dengan rangkaian kecil: *linear feedback shift register* (LFSR) untuk jeda acak dan *finite state machine* (FSM) untuk aturan permainan.",
    "Ukuran rangkaian yang kecil membuat proyek ini cocok untuk mempelajari seluruh alur perancangan chip. Satu kode RTL yang sama diimplementasikan ke FPGA Artix-7, lalu diproses menjadi layout GDSII dengan LibreLane dan PDK terbuka SkyWater Sky130. Hasil keduanya kemudian dibandingkan.")
d.h2("Rumusan Masalah")
d.numbered(["Bagaimana merancang core pengukur waktu reaksi yang portabel, beresolusi 1 ms, berjeda acak, dan mampu mengenali kecurangan?",
            "Bagaimana membuktikan bahwa core bekerja sesuai spesifikasi, termasuk pada kondisi batas dan saat tombol memantul?",
            "Bagaimana mengimplementasikan core yang sama di FPGA tanpa mengubah kode RTL-nya?",
            "Bagaimana hasil *power*, *performance*, dan *area* (PPA) core setelah menjadi layout Sky130, dan bagian mana yang menentukannya?",
            "Apa perbedaan implementasi FPGA dan ASIC untuk rancangan ini?"])
d.h2("Tujuan")
d.p("Tujuan proyek disusun mengikuti komponen rubrik penilaian, seperti pada {t:tujuan}.")
d.tab("t:tujuan", "Tujuan proyek per komponen rubrik", ["Komponen", "Tujuan"], [
    ["Desain RTL", "Membuat core SystemVerilog dengan FSM ber-*enum* minimal empat state, tanpa primitif vendor, dan bersih dari peringatan lint"],
    ["Verifikasi", "Membuat testbench *self-checking* yang membandingkan core dengan golden model dan mencakup semua state serta transisi"],
    ["Implementasi FPGA", "Membuat wrapper terpisah dan menghasilkan bitstream yang memenuhi target clock"],
    ["LibreLane", "Menghasilkan GDSII dengan DRC 0, LVS cocok, dan timing terpenuhi, lalu menganalisis lognya"],
    ["FPGA dan ASIC", "Membandingkan sumber daya, frekuensi, dan daya kedua implementasi"],
    ["Demo", "Menunjukkan alat bekerja secara langsung"]], [3.6, 10.4])
d.h2("Batasan Masalah")
d.bullets(["Rentang ukur 0 sampai 999 ms dengan resolusi 1 ms. Reaksi yang lebih lama ditampilkan sebagai 999.",
           "Core dirancang untuk clock 50 MHz. Ke-41 skenario dijalankan dengan 10 siklus per milidetik, sedangkan nilai hardware 50.000 diperiksa dengan satu putaran penuh.",
           "Layout yang dibuat adalah core, tanpa sel I/O dan *pad ring*, sehingga belum siap dikirim ke pabrik.",
           "Board Basys-3 tidak tersedia. Bitstream sudah dibuat, tetapi demo dilakukan di emulator board DESim.",
           "Netlist hasil layout diperiksa dengan LVS dan analisis timing, tetapi belum disimulasikan ulang."])
d.h2("Sistematika Penulisan")
d.p("Bab I memuat latar belakang, tujuan, dan batasan. Bab II membahas teori yang dipakai. Bab III menjelaskan spesifikasi sistem. Bab IV menguraikan perancangan core, dari diagram blok sampai golden model. Bab V membahas implementasi kode, wrapper, dan konfigurasi LibreLane. Bab VI berisi rencana dan hasil uji, analisis PPA, serta perbandingan FPGA dengan ASIC. Bab VII menutup laporan dengan kesimpulan dan saran. Kode lengkap ada di lampiran.")

# ====================================================================== BAB II
d.h1("Landasan Teori")
d.h2("Waktu Reaksi")
d.p("Waktu reaksi sederhana diukur dengan satu rangsangan dan satu tanggapan, misalnya menekan tombol begitu lampu menyala. Nilainya dipengaruhi jenis rangsangan, usia, kelelahan, dan latihan. Tinjauan literatur oleh Kosinski mencatat reaksi terhadap suara lebih cepat daripada terhadap cahaya, dengan nilai sekitar 200 ms untuk cahaya pada orang dewasa muda [1].",
    "Dua hal dari teori ini memengaruhi rancangan. Pertama, hasil yang mendekati nol hampir pasti berasal dari tebakan, sehingga jeda harus acak. Kedua, perbedaan antarorang hanya puluhan milidetik, sehingga keterlambatan alat harus jauh di bawah 1 ms.")
d.h2("Perancangan Digital dengan SystemVerilog")
d.p("SystemVerilog adalah bahasa deskripsi perangkat keras yang distandarkan sebagai IEEE 1800 [2]. Pada tingkat *register-transfer level* (RTL), perancang menuliskan register dan logika kombinasional di antaranya, lalu alat sintesis menerjemahkannya menjadi gerbang.",
    "Rancangan ini memakai tiga konstruksi SystemVerilog yang membuat maksud perancang diperiksa oleh alat. Blok `always_ff` menyatakan register, blok `always_comb` menyatakan logika kombinasional, dan `typedef enum` memberi nama pada state. Dengan `always_comb`, alat lint bisa memperingatkan kalau ada jalur yang lupa diberi nilai sehingga membentuk *latch* yang tidak diinginkan.")
d.h2("Finite State Machine")
d.p("FSM adalah rangkaian sekuensial yang perilakunya ditentukan oleh state saat ini dan masukannya [3]. Pada FSM Moore, keluaran hanya bergantung pada state. Pada FSM Mealy, keluaran bergantung pada state dan masukan. FSM umumnya ditulis dalam dua bagian: satu blok untuk register state dan satu blok kombinasional untuk menentukan state berikutnya.",
    "State bisa dikodekan dengan beberapa cara. Pengodean biner memakai bit paling sedikit. Pengodean *one-hot* memakai satu bit per state sehingga flip-flop bertambah, tetapi logika penentu state menjadi lebih sederhana. Pilihan ini biasanya diserahkan ke alat sintesis, dan pada proyek ini Yosys dan Vivado ternyata memilih cara yang berbeda.")
d.h2("Linear Feedback Shift Register")
d.p("LFSR adalah register geser yang bit masukannya berasal dari XOR beberapa bit isinya sendiri. Posisi bit yang di-XOR disebut *tap*. Dengan pemilihan tap yang tepat, LFSR *n* bit melewati seluruh 2^{n} - 1 nilai bukan nol sebelum berulang [4]. Nilai nol tidak pernah muncul, karena XOR dari semua nol tetap nol dan register akan macet.",
    "Rancangan ini memakai LFSR 16 bit dengan polinomial x^{16} + x^{14} + x^{13} + x^{11} + 1. Periodenya 65.535 langkah. Angka ini diperiksa dengan program pendek yang menjalankan LFSR dari nilai awal `ACE1` sampai kembali ke nilai yang sama.",
    "Deret LFSR sebenarnya bisa ditebak kalau nilai awalnya diketahui. Pada alat ini, ketidakpastian berasal dari manusia: LFSR berputar 50 juta kali per detik, dan nilainya diambil saat tombol START ditekan. Satu periode penuh hanya berlangsung sekitar 1,31 ms, jauh lebih singkat daripada ketelitian tangan manusia.")
d.h2("Sinyal Asinkron dan Pantulan Tombol")
d.p("Tombol ditekan tanpa memperhatikan clock. Kalau sinyalnya berubah tepat di sekitar tepi clock, flip-flop bisa masuk keadaan *metastable*, yaitu keluaran yang belum pasti 0 atau 1 untuk sesaat. Cara yang umum dipakai adalah dua flip-flop berurutan, sehingga keluaran flip-flop pertama punya waktu satu periode clock untuk stabil sebelum dipakai [5].",
    "Kontak mekanis juga memantul. Satu penekanan bisa terbaca sebagai beberapa penekanan selama beberapa milidetik [6]. Penanganan yang umum adalah menunggu sinyal stabil selama selang tertentu. Cara itu menambah keterlambatan, sehingga tidak cocok untuk alat ukur waktu. Subbab perancangan menjelaskan cara lain yang dipakai di sini.")
d.h2("CMOS dan Sel Standar")
d.p("Gerbang CMOS tersusun dari transistor PMOS yang menghubungkan keluaran ke catu daya dan transistor NMOS yang menghubungkannya ke ground. Dalam keadaan diam, hanya salah satu jaringan yang aktif sehingga arus statisnya sangat kecil [7]. Daya dinamis muncul saat simpul rangkaian berubah nilai, dan besarnya sebanding dengan aktivitas, kapasitansi, kuadrat tegangan, dan frekuensi.",
    "Pada perancangan chip digital, gerbang tidak digambar satu per satu. Pabrik menyediakan pustaka sel standar, yaitu gerbang dan flip-flop yang sudah digambar dengan tinggi seragam dan sudah dikarakterisasi waktu serta dayanya. Alat sintesis memilih sel, lalu alat penempatan menyusunnya dalam baris.")
d.h2("PDK Terbuka SkyWater Sky130")
d.p("*Process design kit* (PDK) adalah kumpulan berkas yang menghubungkan rancangan dengan proses pabrik: aturan desain, model transistor, dan pustaka sel. Sky130 adalah PDK terbuka untuk proses 130 nm milik SkyWater [8]. Proyek ini memakai varian Sky130A dan pustaka `sky130_fd_sc_hd`, yaitu pustaka kerapatan tinggi dengan tegangan nominal 1,8 V.",
    "Sifat transistor berubah menurut variasi proses, tegangan, dan suhu (PVT). Karena itu timing diperiksa di beberapa *corner*. Rancangan diperiksa di tiga corner PVT, masing-masing dengan tiga asumsi kawat (minimum, nominal, maksimum), sehingga totalnya sembilan. {t:corner} menjelaskan ketiga corner PVT.")
d.tab("t:corner", "Corner PVT yang diperiksa", ["Corner", "Proses", "Suhu", "Tegangan", "Kegunaan"], [
    ["`tt_025C_1v80`", "Tipikal", "25 °C", "1,80 V", "Nilai acuan daya dan kecepatan"],
    ["`ss_100C_1v60`", "Lambat", "100 °C", "1,60 V", "Kasus terburuk untuk setup"],
    ["`ff_n40C_1v95`", "Cepat", "-40 °C", "1,95 V", "Kasus terburuk untuk hold"]], [3.6, 1.9, 1.8, 2.0, 4.7], center=(1, 2, 3))
d.h2("Alur RTL-to-GDSII dan LibreLane")
d.p("LibreLane adalah alur otomatis dari RTL ke GDSII yang merangkai perangkat lunak terbuka [9]. LibreLane melanjutkan OpenLane, yang pertama kali dipublikasikan pada 2020 [10]. {g:alur} memperlihatkan tahapan utamanya.")
d.fig("g:alur", G + "d05-alur.png", "Alur RTL-to-GDSII")
d.bullets(["**Sintesis.** Yosys [11] mengubah RTL menjadi netlist sel standar.",
           "**Floorplan.** OpenROAD [12] menentukan ukuran die, baris sel, posisi pin, dan jaringan catu daya.",
           "**Penempatan.** Sel disusun di dalam core supaya kawatnya pendek dan tidak berdesakan.",
           "**Pohon clock.** Buffer ditambahkan supaya clock tiba hampir bersamaan di semua flip-flop.",
           "**Routing.** Kawat logam digambar sesuai aturan desain.",
           "**Signoff.** Layout diperiksa: DRC untuk aturan desain, LVS untuk kecocokan dengan netlist, dan STA untuk timing."])
d.h2("Analisis Timing Statis")
d.p("Analisis timing statis (STA) menghitung waktu tempuh setiap jalur tanpa simulasi. Pada pemeriksaan setup, data harus tiba sebelum tepi clock berikutnya. Selisih antara waktu yang tersedia dan waktu tiba disebut *slack*. Slack positif berarti terpenuhi. Pada pemeriksaan hold, data tidak boleh berubah terlalu cepat setelah tepi clock.",
    "Frekuensi maksimum diperkirakan dari slack terburuk antar-register:")
d.eq("f maks", "1", "T clock - slack setup terburuk")
d.p("Nilai ini adalah perkiraan. Alat berhenti mengoptimalkan setelah target tercapai, sehingga frekuensi yang lebih tinggi mungkin masih bisa diraih dengan target yang lebih ketat.")
d.h2("Arsitektur FPGA")
d.p("FPGA berisi blok logika yang bisa diatur ulang. Pada Artix-7, blok dasarnya adalah *look-up table* (LUT) 6 masukan dan flip-flop yang dikelompokkan dalam *slice* [13]. Satu LUT bisa menjalankan fungsi apa pun dari enam masukan, sehingga beberapa gerbang sering cukup ditampung satu LUT.",
    "FPGA juga punya blok khusus. Rancangan ini memakai *mixed-mode clock manager* (MMCM) untuk membuat clock 50 MHz dari osilator 100 MHz, dan BUFG untuk menyebarkan clock ke seluruh chip [14]. Kedua blok itu khas AMD, sehingga hanya boleh ada di wrapper, bukan di core.",
    "Board sasaran adalah Digilent Basys-3 dengan FPGA `xc7a35tcpg236-1` [15]. Untuk demo dipakai DESim, yaitu emulator board DE1-SoC yang menampilkan tombol, LED, dan 7-segment di layar dan dihubungkan dengan simulator HDL [16].")

# ====================================================================== BAB III
d.h1("Spesifikasi Sistem")
d.h2("Kebutuhan Fungsional")
d.p("{t:fungsional} merangkum perilaku yang harus dipenuhi. Kode kebutuhan dipakai lagi pada rencana uji di Bab VI.")
d.tab("t:fungsional", "Kebutuhan fungsional", ["Kode", "Kebutuhan"], [
    ["F1", "Setelah reset, alat siap dan menampilkan `---`"],
    ["F2", "START memulai putaran dengan jeda acak 2000 sampai 4047 ms, tampilan padam"],
    ["F3", "Saat jeda habis, LED GO menyala dan penghitungan dimulai dari 0"],
    ["F4", "REACT menghentikan penghitungan dan menampilkan waktu dalam milidetik"],
    ["F5", "REACT sebelum LED GO menyala dianggap curang: LED FOUL menyala dan tampil `Err`"],
    ["F6", "Tanpa REACT, penghitungan berhenti sendiri di 999"],
    ["F7", "Pantulan tombol tidak boleh terbaca sebagai penekanan baru"],
    ["F8", "Tombol yang tidak relevan pada suatu keadaan harus diabaikan"],
    ["F9", "Reset mengembalikan alat ke keadaan siap dari keadaan mana pun"]], [1.8, 12.2], center=(0,))
d.h2("Spesifikasi Teknis")
d.p("{t:teknis} menunjukkan target teknisnya. Kecepatan ditempatkan terakhir karena 50 MHz sudah jauh lebih cepat daripada yang dibutuhkan untuk mengukur milidetik. Area dan daya lebih penting, sebab fungsi seperti ini paling masuk akal menjadi blok kecil di dalam chip lain.")
d.tab("t:teknis", "Spesifikasi teknis", ["Butir", "Nilai"], [
    ["Target clock", "50 MHz (periode 20 ns)"], ["Resolusi dan rentang", "1 ms, 000 sampai 999 ms"],
    ["Jeda acak", "2000 + (0 sampai 2047) ms"], ["Penguncian tombol", "Sekitar 10 ms sejak tepi pertama"],
    ["Pin I/O core", "27 bit: 4 masukan dan 23 keluaran"], ["PDK", "SkyWater Sky130A"],
    ["Pustaka sel", "`sky130_fd_sc_hd`"], ["FPGA", "AMD Artix-7 `xc7a35tcpg236-1`"],
    ["Prioritas PPA", "Area, lalu daya, lalu kecepatan"]], [4.6, 9.4])
d.h2("Blackbox dan Pinout")
d.p("{g:blackbox} memperlihatkan core sebagai kotak hitam, dan {t:pinout} menjelaskan setiap pinnya.")
d.fig("g:blackbox", G + "d01-blackbox.png", "Blackbox `reaction_core`", 13.5)
d.tab("t:pinout", "Pinout core `reaction_core`", ["Pin", "Arah", "Lebar", "Fungsi"], [
    ["`clk`", "Masuk", "1", "Clock 50 MHz"], ["`rst_n`", "Masuk", "1", "Reset asinkron, aktif rendah"],
    ["`btn_start`", "Masuk", "1", "Tombol START, asinkron, aktif tinggi"], ["`btn_react`", "Masuk", "1", "Tombol REACT, asinkron, aktif tinggi"],
    ["`led_go`", "Keluar", "1", "Menyala saat pemain harus menekan REACT"], ["`led_foul`", "Keluar", "1", "Menyala saat pemain curang"],
    ["`seg_hundreds`", "Keluar", "7", "7-segment digit ratusan"], ["`seg_tens`", "Keluar", "7", "7-segment digit puluhan"],
    ["`seg_ones`", "Keluar", "7", "7-segment digit satuan"]], [3.6, 1.9, 1.6, 6.9], center=(1, 2))
d.p("Urutan bit 7-segment adalah `{g,f,e,d,c,b,a}` dan aktif tinggi. Core mengeluarkan tiga digit sekaligus tanpa multipleks. Dengan begitu core tidak bergantung pada susunan 7-segment board tertentu, dan urusan multipleks diserahkan ke wrapper. {t:segmen} memuat kode yang dipakai.")
d.tab("t:segmen", "Kode 7-segment (heksadesimal)", ["Tampilan", "Kode", "Tampilan", "Kode", "Tampilan", "Kode"], [
    ["0", "3F", "5", "6D", "-", "40"], ["1", "06", "6", "7D", "E", "79"], ["2", "5B", "7", "07", "r", "50"],
    ["3", "4F", "8", "7F", "padam", "00"], ["4", "66", "9", "6F", "", ""]], [2.6, 2.0, 2.6, 2.0, 2.6, 2.0], center=range(6))
d.h2("Pemilihan PDK")
d.p("Sky130 dipilih karena dokumentasi dan contohnya paling banyak, didukung langsung oleh LibreLane, dan menjadi contoh utama di tugas ini. Proses 130 nm juga cukup cepat untuk target 50 MHz. Pustaka `sky130_fd_sc_hd` dipilih karena selnya paling rapat, sesuai dengan prioritas area.")

# ====================================================================== BAB IV
d.h1("Perancangan Sistem")
d.h2("Diagram Blok dan Partisi Datapath dan Control Path")
d.p("Core dibagi menjadi *control path* yang mengambil keputusan dan *datapath* yang menghitung. {g:datapath} memperlihatkan hubungan antarsubmodul.")
d.fig("g:datapath", G + "d02-datapath.png", "Diagram blok `reaction_core` dan hubungan antarsubmodul")
d.p("Control path terdiri atas FSM dan dua pengondisi tombol. Datapath terdiri atas pembagi clock, LFSR, penghitung jeda, penghitung BCD, dekoder tampilan, dan register keluaran. FSM memberi perintah lewat tiga sinyal: `begin_wait` untuk memuat jeda baru, `begin_go` untuk mengosongkan penghitung BCD, dan `count_en` untuk menambah hitungan setiap tick. `begin_wait` dan `begin_go` juga mengosongkan pembagi clock. Keduanya digambar sebagai label berwarna di samping blok yang menerimanya. Datapath melapor balik lewat dua kondisi, yaitu jeda habis dan `at_max`.")
d.h2("Hierarki Modul")
d.p("{g:hierarki} menunjukkan bahwa `reaction_core` dipakai oleh tiga modul berbeda tanpa diubah: wrapper Basys-3, wrapper DESim, dan testbench. LibreLane memproses `reaction_core` langsung sebagai modul puncak. {t:modul} menjelaskan tugas tiap submodul.")
d.fig("g:hierarki", G + "d04-hierarki.png", "Hierarki modul", 13.5)
d.tab("t:modul", "Submodul penyusun core", ["Modul", "Jumlah", "Register", "Tugas"], [
    ["`tick_gen`", "1", "16 bit", "Menghasilkan pulsa `tick` satu siklus setiap 1 ms"],
    ["`btn_cond`", "2", "7 bit", "Sinkronisasi tombol, deteksi tepi, dan penguncian pantulan"],
    ["`lfsr16`", "1", "16 bit", "Menghasilkan angka acak 11 bit"],
    ["`bcd_counter3`", "1", "12 bit", "Menghitung 000 sampai 999 langsung dalam desimal"],
    ["`seg7`", "3", "0", "Mengubah kode 4 bit menjadi pola 7-segment"],
    ["`reaction_core`", "1", "38 bit", "FSM (3), penghitung jeda (12), dan register keluaran (23)"]], [3.4, 1.7, 2.0, 6.9], center=(1, 2))
d.p("Jumlah seluruh register di RTL adalah 16 + 2 × 7 + 16 + 12 + 38 = 96 bit. Angka ini dipakai di Bab VI untuk memeriksa hasil sintesis.")
d.h2("State Diagram")
d.p("FSM punya lima state yang ditulis sebagai *enum*. {g:fsm} memperlihatkan diagramnya, {t:state} menjelaskan keluaran tiap state, dan {t:transisi} mendaftar semua transisi.")
d.fig("g:fsm", G + "d03-fsm.png", "State diagram", 13.5)
d.tab("t:state", "Keluaran dan masukan yang diabaikan pada tiap state", ["State", "Tampilan", "GO", "FOUL", "Diabaikan"], [
    ["`S_IDLE`", "`---`", "0", "0", "REACT"], ["`S_WAIT`", "padam", "0", "0", "START"], ["`S_GO`", "padam", "1", "0", "START"],
    ["`S_RESULT`", "waktu (ms)", "0", "0", "REACT"], ["`S_FOUL`", "`Err`", "0", "1", "REACT"]], [3.4, 3.6, 1.8, 1.8, 3.4], center=(1, 2, 3, 4))
d.tab("t:transisi", "Tabel transisi FSM", ["Dari", "Syarat", "Ke"], [
    ["`S_IDLE`", "`start_p`", "`S_WAIT`"], ["`S_WAIT`", "`react_p`", "`S_FOUL`"], ["`S_WAIT`", "`delay_ms = 0` dan tidak ada `react_p`", "`S_GO`"],
    ["`S_GO`", "`react_p` atau `at_max`", "`S_RESULT`"], ["`S_RESULT`", "`start_p`", "`S_WAIT`"], ["`S_FOUL`", "`start_p`", "`S_WAIT`"]], [3.4, 7.2, 3.4])
d.p("Pada `S_WAIT`, REACT diperiksa lebih dulu daripada habisnya jeda. Kalau keduanya terjadi pada siklus yang sama, hasilnya curang, sebab LED belum sempat menyala ketika tombol ditekan.")
d.h2("Cara Kerja Core")
d.p("{g:flowchart} menggambarkan satu putaran permainan dari sisi rangkaian.")
d.fig("g:flowchart", G + "d06-flowchart.png", "Flowchart cara kerja core", 12.0)
d.numbered(["**Siap.** Setelah reset, FSM berada di `S_IDLE` dan layar menampilkan `---`. LFSR sudah berputar sejak reset dilepas.",
            "**Mulai.** Saat START diterima, 11 bit terbawah LFSR ditambah 2000 dan dimuat ke `delay_ms`. Layar dipadamkan supaya tidak memberi petunjuk.",
            "**Menunggu.** Setiap 1 ms, `delay_ms` berkurang satu. Kalau REACT ditekan di sini, FSM pindah ke `S_FOUL`.",
            "**GO.** Saat `delay_ms` mencapai nol, LED GO menyala, penghitung BCD dikosongkan, dan pembagi clock dimulai ulang dari nol.",
            "**Mengukur.** Penghitung BCD bertambah satu setiap 1 ms sampai REACT ditekan atau mencapai 999.",
            "**Hasil.** Angka terakhir ditahan di layar sampai START ditekan lagi."])
d.h3("Contoh Kerja")
d.p("Contoh ini diambil dari skenario uji `normal_215ms`. Saat START diterima, 11 bit terbawah LFSR bernilai 960, sehingga jeda menjadi 2000 + 960 = 2960 ms. LED GO menyala setelah jeda itu. Pemain menekan REACT 215 ms kemudian. {g:contoh} memperlihatkan urutan waktunya.")
d.fig("g:contoh", G + "d07-contoh.png", "Urutan waktu contoh kerja 215 ms", 13.5)
d.p("Pada 50 MHz, 215 ms sama dengan 215 × 50.000 = 10.750.000 siklus clock. Penghitung BCD berisi ratusan = 2, puluhan = 1, dan satuan = 5. Dekoder mengubahnya menjadi `5B`, `06`, dan `6D`, yaitu pola angka 2, 1, dan 5 sesuai {t:segmen}.")
d.h2("Keputusan Rancangan")
d.h3("Debounce Tepi Pertama")
d.p("Debounce yang menunggu tombol stabil selama 10 ms akan menambah 10 ms ke setiap hasil, atau sekitar 5% dari waktu reaksi 200 ms. Pada rancangan ini tepi pertama langsung diterima, lalu tombol dikunci selama 10 tick. Pantulan yang datang setelahnya diabaikan, dan keterlambatannya hanya beberapa siklus clock.",
    "Penguncian juga berlaku saat tombol dilepas. Tanpa itu, pantulan ketika pemain mengangkat jari bisa terbaca sebagai penekanan baru. Kasus ini terbukti penting saat pengujian dan dibahas di Bab VI.")
d.h3("Penyejajaran Fase Pembagi Clock")
d.p("Kalau pembagi clock berjalan bebas, LED GO bisa menyala di tengah milidetik, dan hasil bisa meleset sampai 1 ms. Karena itu `tick_gen` dikosongkan tepat saat FSM masuk `S_GO`. Milidetik pertama selalu utuh, dan hasilnya selalu dibulatkan ke bawah.")
d.h3("Penghitung Langsung dalam BCD")
d.p("Penghitung biner memerlukan rangkaian pengubah biner ke desimal, yang biasanya berisi pembagian atau penggeseran bertahap. Penghitung ini menyimpan setiap digit desimal dalam 4 bit, sehingga hasilnya bisa langsung masuk ke dekoder 7-segment.")
d.h3("Register Keluaran")
d.p("Semua keluaran melewati flip-flop. LED dan 7-segment tidak akan berkedip sesaat ketika logika di belakangnya berubah, dan jalur waktu dari register ke pin menjadi pendek. Biayanya 23 flip-flop dan keterlambatan satu siklus.")
d.h2("Golden Model")
d.p("Golden model adalah acuan yang dianggap benar saat menguji RTL. Model ditulis dalam Python berdasarkan kebutuhan di {t:fungsional}. LFSR dan pengondisi tombol harus mengikuti aturan yang sama dengan RTL, sebab nilainya dibandingkan per siklus. Perbedaan utamanya ada pada cara menghitung waktu: RTL memakai penghitung yang bertambah setiap tick, sedangkan model mencatat siklus saat LED GO menyala dan menghitung selisihnya dengan siklus saat REACT diterima.")
d.code("ms = (t - self.go_t) // N\nif react or ms >= 999:\n    self.state = \"RESULT\"\n    self.shown = f\"{min(ms, 999):03d}\"")
d.p("Karena caranya berbeda, kesalahan penghitungan waktu pada satu sisi kecil kemungkinannya terulang di sisi lain. Model menghasilkan tiga berkas yang dibaca testbench: stimulus tombol, keluaran yang diharapkan, dan penanda akhir setiap skenario.")

# ====================================================================== BAB V
d.h1("Implementasi")
d.h2("Lingkungan Kerja")
d.p("{t:alat} mendaftar perangkat lunak yang dipakai. Simulasi awal dan LibreLane dijalankan di mesin virtual Ubuntu, sedangkan Vivado dan DESim dijalankan di Windows.")
d.tab("t:alat", "Perangkat lunak", ["Kegunaan", "Perangkat lunak", "Versi"], [
    ["Simulasi RTL", "Icarus Verilog, Verilator, dan XSim", "12.0, 5.020, dan 2025.2"], ["Lint", "Verilator `-Wall`", "5.020"], ["Golden model", "Python", "3"],
    ["FPGA", "AMD Vivado", "2025.2"], ["Emulator board", "DESim", "2.4"], ["RTL-to-GDSII", "LibreLane (lewat Nix)", "3.1.1"],
    ["PDK", "Sky130A, `sky130_fd_sc_hd`", "dipasang lewat Ciel"]], [3.6, 6.4, 4.0])
d.h2("Pembagian Peran")
d.p("{t:peran} memuat bagian yang menjadi tanggung jawab setiap anggota. Porsinya dihitung dari bobot rubrik: verifikasi (15), LibreLane (25), serta perbandingan FPGA dan ASIC (10) untuk Andi; desain RTL (20), implementasi FPGA (15), dan demo (15) untuk Haiqal. Masing-masing berjumlah 50. Bantuan AI dalam pengerjaan dijelaskan di halaman Pernyataan Penggunaan AI.")
d.tab("t:peran", "Pembagian peran anggota tim", ["Anggota", "Peran", "Tanggung jawab", "Porsi"], [
    ["Andi Valent Frandira", "Verifikasi dan desain fisik", "Testbench, golden model, tabel uji, LibreLane, analisis PPA, tabel FPGA dan ASIC", "50%"],
    ["Muhammad Haiqal", "Desain RTL dan FPGA", "Core, diagram rancangan, wrapper Basys-3, laporan Vivado, demo DESim", "50%"]], [3.2, 3.2, 5.8, 1.8], center=(3,))
d.h2("Implementasi RTL Core")
d.p("Bagian ini membahas potongan kode yang paling menentukan. Kode lengkap ada di Lampiran A.")
d.h3("FSM")
d.p("Penentuan state berikutnya ditulis dalam satu blok `always_comb`. Baris pertama memberi nilai bawaan, sehingga tidak ada jalur yang membentuk latch. Cabang `default` mengembalikan FSM ke `S_IDLE` kalau register state berisi kode yang tidak terpakai.")
d.code("""always_comb begin
  next_state = state;
  case (state)
    S_IDLE:   if (start_p)             next_state = S_WAIT;
    S_WAIT:   if (react_p)             next_state = S_FOUL;
              else if (delay_ms == '0) next_state = S_GO;
    S_GO:     if (react_p || at_max)   next_state = S_RESULT;
    S_RESULT: if (start_p)             next_state = S_WAIT;
    S_FOUL:   if (start_p)             next_state = S_WAIT;
    default:                           next_state = S_IDLE;
  endcase
end""")
d.h3("Pengondisi Tombol")
d.p("Dua flip-flop `sync` menangani metastabilitas. Perubahan diterima hanya kalau nilainya berbeda dari `level` dan pengunci sudah nol. Sinyal `press` hanya aktif untuk perubahan dari lepas ke tekan.")
d.code("""assign accept = (sync[1] != level) && (lock == '0);
assign press  = accept && sync[1];
...
sync <= {sync[0], btn};
if (accept) begin
  level <= sync[1];
  lock  <= W'(LOCK_MS);        // kunci 10 tick
end else if (tick && lock != '0)
  lock <= lock - 1'b1;""")
d.h3("LFSR dan Jeda Acak")
d.p("LFSR bergeser setiap clock tanpa syarat. Penghitung jeda memuat nilai baru hanya saat `begin_wait` aktif, lalu berkurang setiap tick.")
d.code("""q <= {q[14:0], q[15] ^ q[13] ^ q[12] ^ q[10]};   // lfsr16
...
if (begin_wait)             // 2000 sampai 4047 ms
  delay_ms <= DELAY_MIN_MS + {1'b0, rnd};
else if (tick && delay_ms != '0)
  delay_ms <= delay_ms - 12'd1;""")
d.h2("Implementasi Testbench")
d.p("Testbench membaca berkas stimulus dan harapan, lalu membandingkan **seluruh 23 bit keluaran pada setiap siklus clock**, bukan hanya di akhir skenario. Kesalahan sesaat pun akan tertangkap. Testbench juga mencatat pasangan state sebelum dan sesudah tiap tepi clock untuk menghitung cakupan transisi.")
d.code("""got = {led_go, led_foul, seg_h, seg_t, seg_o};
checks = checks + 1;
if (got !== want) begin
  errors = errors + 1;
  sc_errors = sc_errors + 1;
end""")
d.p("Operator `!==` dipakai supaya nilai `x` ikut dianggap salah. Parameter `CLKS_PER_MS` diatur 10 di simulasi supaya satu putaran tidak memerlukan ratusan juta siklus. Logikanya tetap sama, hanya panjang milidetiknya yang dipersingkat.")
d.h2("Wrapper dan Constraint FPGA")
d.p("Semua hal yang khusus untuk board ditempatkan di `basys3_top`: MMCM dan BUFG untuk clock, sinkronisasi pelepasan reset, serta multipleks 7-segment. Antarmukanya ada di {t:wrapper}. Berkas `basys3.xdc` memuat lokasi pin dan clock 100 MHz, sedangkan clock 50 MHz diturunkan otomatis oleh Vivado dari MMCM.")
d.tab("t:wrapper", "Antarmuka wrapper `basys3_top`", ["Port", "Arah", "Lebar", "Fungsi", "Pin FPGA"], [
    ["`clk_100m`", "Masuk", "1", "Osilator 100 MHz", "W5"], ["`btn_c`", "Masuk", "1", "START", "U18"], ["`btn_u`", "Masuk", "1", "REACT", "T18"],
    ["`btn_d`", "Masuk", "1", "RESET", "U17"], ["`led`", "Keluar", "16", "8 LED kanan GO, 4 LED kiri FOUL", "U16 sampai L1"],
    ["`seg`, `dp`", "Keluar", "7, 1", "7-segment, aktif rendah", "W7 sampai U7, V7"], ["`an`", "Keluar", "4", "Pemilih digit, aktif rendah", "U2, U4, V4, W4"]],
    [2.5, 1.7, 1.5, 4.9, 3.4], center=(1, 2))
d.p("Sinyal tombol, LED, dan 7-segment diberi `set_false_path`, karena tombol sudah disinkronkan di core dan keluarannya hanya dilihat manusia.")
d.h2("Konfigurasi LibreLane")
d.p("LibreLane dijalankan dengan `config.json` berikut. Berkas ini juga dilampirkan di Lampiran C.")
d.code(rd("librelane/config.json"))
d.p("Alasan pemilihan tiap parameter ada di {t:config}.")
d.tab("t:config", "Parameter `config.json`", ["Parameter", "Nilai", "Alasan"], [
    ["`CLOCK_PERIOD`", "20,0 ns", "Target 50 MHz"], ["`FP_CORE_UTIL`", "50%", "Memberi ruang untuk buffer dan pohon clock"],
    ["`PL_TARGET_DENSITY_PCT`", "60%", "Sedikit di atas utilisasi supaya sel tetap berdekatan"],
    ["`DESIGN_REPAIR_MAX_SLEW_PCT`", "40", "Margin perbaikan slew setelah penempatan"],
    ["`RUN_POST_GRT_DESIGN_REPAIR`", "true", "Mengulang perbaikan setelah routing global"],
    ["`GRT_DESIGN_REPAIR_MAX_SLEW_PCT`", "30", "Margin perbaikan slew pada tahap itu"]], [7.1, 1.7, 5.2], center=(1,))
d.p("Tiga parameter terakhir ditambahkan setelah run pertama. Alasannya dibahas pada analisis PPA di Bab VI.")
d.h2("Implementasi Demo di DESim")
d.p("DESim menampilkan board DE1-SoC, sehingga dibuat wrapper kedua bernama `top`. Wrapper ini membalik polaritas tombol dan 7-segment, karena keduanya aktif rendah di board tersebut. Core tidak diubah.",
    "DESim biasanya memakai simulator Questa atau ModelSim. Lisensi Questa di laptop yang dipakai sudah habis, sehingga simulatornya diganti XSim dari Vivado. DESim bertukar data dengan simulator berupa teks melalui koneksi lokal, jadi cukup dibuat jembatan kecil dalam bahasa C yang dipanggil testbench setiap 1 ms.",
    "Jembatan itu juga menjaga waktu simulasi sama dengan waktu nyata. Setiap milidetik, waktu simulasi dibandingkan dengan jam laptop, lalu simulasi ditahan kalau terlalu cepat. `CLKS_PER_MS` diatur 50 supaya simulator sanggup mengikuti waktu nyata.")

# ====================================================================== BAB VI
d.h1("Pengujian dan Analisis")
d.h2("Rencana Uji Simulasi RTL")
d.p("Pengujian terdiri atas 41 skenario: 21 skenario terarah untuk setiap kebutuhan dan kondisi batas, serta 20 skenario acak. {t:rencana} memuat pola uji, pin yang diamati, dan hasil yang diharapkan. Nilai `seg` ditulis berurutan ratusan, puluhan, satuan dalam heksadesimal. Waktu dihitung sejak LED GO menyala.")
SEG = dict(zip("0123456789-Er", "3F 06 5B 4F 66 6D 7D 07 7F 6F 40 79 50".split()))
seg = lambda s: " ".join(SEG[c] for c in s)
ev = json.load(open(G + "data-skenario.json"))
POLA = {
    "reset_ke_idle": ("F1", "Reset ditahan 5 siklus lalu dilepas", "---"),
    "react_diabaikan_di_idle": ("F8", "REACT ditekan sebelum START", "---"),
    "normal_215ms": ("F2-F4", "START, tunggu GO, REACT pada 215,3 ms", "215"),
    "react_diabaikan_di_result": ("F8", "REACT ditekan lagi saat hasil tampil", "215"),
    "curang_saat_menunggu": ("F5", "START, lalu REACT sekitar 0,5 detik kemudian", "Err"),
    "react_diabaikan_di_foul": ("F8", "REACT ditekan lagi saat `Err` tampil", "Err"),
    "curang_siklus_terakhir": ("F5", "REACT tepat pada siklus terakhir sebelum GO", "Err"),
    "batas_0ms": ("F4", "REACT pada siklus pertama GO", "000"),
    "batas_0ms_akhir": ("F4", "REACT pada siklus terakhir sebelum 1 ms", "000"),
    "batas_1ms_awal": ("F4", "REACT tepat pada 1 ms", "001"),
    "batas_99ms_akhir": ("F4", "REACT satu siklus sebelum 100 ms", "099"),
    "batas_100ms_awal": ("F4", "REACT tepat pada 100 ms", "100"),
    "batas_998ms_akhir": ("F4", "REACT satu siklus sebelum 999 ms", "998"),
    "tepat_999ms": ("F4", "REACT tepat pada 999 ms", "999"),
    "batas_waktu_999ms": ("F6", "REACT tidak ditekan selama 1100 ms", "999"),
    "tombol_memantul": ("F7", "START memantul 4 kali, REACT memantul 5 kali pada 321 ms", "321"),
    "start_diabaikan_saat_main": ("F8", "START ditekan saat WAIT dan GO, REACT pada 456 ms", "456"),
    "react_ditahan_sejak_awal": ("F7, F8", "REACT ditahan sejak sebelum START, dilepas saat GO, ditekan lagi pada 780 ms", "780"),
    "react_lepas_memantul_wait": ("F7", "REACT yang ditahan dilepas dengan 5 pantulan saat WAIT, ditekan pada 234 ms", "234"),
    "start_lepas_memantul_hasil": ("F7", "START ditahan, REACT pada 345 ms, lalu START dilepas dengan 5 pantulan", "345"),
    "reset_saat_go": ("F9", "Reset ditekan 40 ms setelah GO", "---")}
rows = []
for name, delay, react_ms, shown in ev:
    if name in POLA:
        kode, pola, want = POLA[name]
    else:
        kode, want = "F2-F4", f"{int(react_ms):03d}"
        pola = f"Acak: jeda {delay} ms, REACT pada {react_ms:.1f} ms".replace(".", ",")
    assert want == shown, (name, want, shown)          # hasil RTL dari rekaman waveform
    led = "GO=0, FOUL=" + ("1" if want == "Err" else "0")
    rows.append((name, kode, pola, led, want, shown))
assert len(rows) == 41 and "HASIL AKHIR: PASS" in rd("docs/bukti/simulasi-xsim.log")
short = lambda n: f"`{n}`"
d.tab("t:rencana", "Rencana uji simulasi RTL", ["No", "Kebutuhan", "Pola uji", "Pin keluaran", "Hasil yang diharapkan"],
      [[i + 1, k, p, "`led_*`, `seg_*`", f"{l}\u2002seg = {seg(w)} ({w})"] for i, (n, k, p, l, w, s) in enumerate(rows)], [0.9, 2.1, 5.0, 2.2, 3.8], center=(0, 1, 3))
d.p("Skenario batas dipilih karena kesalahan penghitung biasanya muncul tepat di pergantian nilai. Skenario 099 ke 100 menguji pembawa dari satuan sampai ratusan, dan skenario 999 menguji batas atas.")
d.section(fmt="decimal", start=1)

d.h2("Hasil Uji Simulasi RTL")
d.p("{t:hasil} memakai skenario yang sama dengan rencana, ditambah hasil uji dan kesimpulan. Kolom hasil dibaca dari sinyal RTL yang direkam saat simulasi.")
d.tab("t:hasil", "Hasil uji simulasi RTL", ["No", "Skenario", "Pola uji", "Pin keluaran", "Hasil yang diharapkan", "Hasil uji", "Kesimpulan"],
      [[i + 1, short(n), p, "`led_*`, `seg_*`", f"{l}, seg = {seg(w)} ({w})", f"{l}, seg = {seg(s)} ({s})", "Tercapai"] for i, (n, k, p, l, w, s) in enumerate(rows)],
      [0.9, 5.4, 4.6, 2.0, 3.7, 3.7, 2.4], center=(0, 3, 6))
d.section(landscape=True)

d.p("Seluruh 41 skenario tercapai. Ringkasan simulasinya ada di {t:ringkas}.")
d.tab("t:ringkas", "Ringkasan simulasi", ["Butir", "Hasil"], [
    ["Skenario", "41 PASS, 0 FAIL"], ["Siklus yang dibandingkan", "1.278.719, tanpa selisih"], ["Transisi FSM", "6 dari 6 tercakup"],
    ["Lint `verilator -Wall`", "Tanpa peringatan"], ["Simulator", "Icarus Verilog, Verilator, dan XSim memberi hasil yang sama"]], [5.0, 9.0])
d.p("Potongan akhir log simulasi:")
d.code("Skenario: 41 PASS, 0 FAIL | siklus dibandingkan: 1278719\n          beda: 0 | transisi belum tercakup: 0\nHASIL AKHIR: PASS")
d.h2("Waveform")
d.p("Waveform berikut digambar dari rekaman simulasi yang sama. Setiap jenis skenario diwakili satu gambar. Dua puluh skenario acak berpola sama, sehingga diwakili skenario 22 dan 41. Sumbu datar menunjukkan siklus clock, dengan 10 siklus sama dengan 1 ms. Bagian biru penuh pada `delay_ms`, `tens`, dan `ones` berarti nilainya berubah terlalu cepat untuk ditulis satu per satu.")
d.h3("Reset dan Putaran Normal")
d.p("Pada {g:w01}, REACT ditekan saat `S_IDLE`. Pulsa `react_p` muncul, tetapi state tidak berubah. Ini memenuhi skenario 1 dan 2.")
d.fig("g:w01", G + "w01-reset.png", "Reset dan REACT saat `S_IDLE` (skenario 1 dan 2)")
d.p("{g:w02} memperlihatkan satu putaran lengkap. Jeda 2960 ms berjalan di `S_WAIT`, lalu LED GO menyala dan penghitung berjalan sampai 215. REACT kedua yang ditekan saat `S_RESULT` tidak mengubah hasil.")
d.fig("g:w02", G + "w02-normal.png", "Putaran normal 215 ms (skenario 3 dan 4)")
d.p("{g:w13} memperbesar saat REACT ditekan. Dari pin sampai `react_p` aktif diperlukan dua tepi clock, paling lama 40 ns pada 50 MHz. State berpindah pada tepi berikutnya, sehingga totalnya paling lama 60 ns, atau 0,006% dari resolusi 1 ms. Angka ini berlaku selama tombol tidak sedang dikunci oleh debounce.")
d.fig("g:w13", G + "w13-latensi.png", "Keterlambatan dari tombol sampai FSM")
d.h3("Pengenalan Kecurangan")
d.p("Bagian atas {g:w03} menunjukkan REACT yang ditekan saat menunggu: FSM masuk `S_FOUL` dan LED FOUL menyala. Bagian bawah adalah kasus tersulit, yaitu REACT diterima tepat ketika `delay_ms` sudah nol. State tetap berpindah ke `S_FOUL`, sesuai aturan prioritas pada {t:transisi}.")
d.fig("g:w03", G + "w03-curang.png", "Kecurangan saat menunggu dan pada siklus terakhir (skenario 5 sampai 7)")
d.h3("Kondisi Batas")
d.p("{g:w04} memperlihatkan bahwa hasil baru berubah dari 0 menjadi 1 tepat setelah satu milidetik penuh. Selisih satu siklus antara panel kedua dan ketiga menghasilkan angka yang berbeda, sesuai harapan.")
d.fig("g:w04", G + "w04-batas-bawah.png", "Batas 0 dan 1 ms (skenario 8 sampai 10)")
d.p("Pada {g:w05}, digit satuan dan puluhan kembali ke 0 bersamaan dengan naiknya digit ratusan.")
d.fig("g:w05", G + "w05-batas-tengah.png", "Pembawa dari 099 ke 100 (skenario 11 dan 12)")
d.p("Pada panel terakhir {g:w06}, `react_p` tidak pernah aktif, tetapi FSM tetap berpindah ke `S_RESULT` satu siklus setelah penghitung mencapai 999.")
d.fig("g:w06", G + "w06-batas-atas.png", "Batas 998 dan 999 ms serta batas waktu (skenario 13 sampai 15)", 13.0)
d.h3("Pantulan dan Tombol yang Diabaikan")
d.p("Pada {g:w07}, pin tombol naik turun beberapa kali, tetapi hanya satu pulsa yang diteruskan ke FSM, yaitu pada tepi pertama.")
d.fig("g:w07", G + "w07-pantulan.png", "Pantulan saat tombol ditekan (skenario 16)")
d.p("Pada {g:w08}, START ditekan sekali saat `S_WAIT` dan sekali saat `S_GO`. Pulsa `start_p` muncul, tetapi jeda dan penghitungan tidak terganggu.")
d.fig("g:w08", G + "w08-abaikan-start.png", "START diabaikan saat permainan berjalan (skenario 17)")
d.p("{g:w09} menguji pemain yang menahan REACT sejak awal. Tombol yang ditahan tidak menghasilkan pulsa baru, sehingga tidak dihitung sebagai reaksi maupun kecurangan.")
d.fig("g:w09", G + "w09-ditahan.png", "REACT ditahan sejak sebelum START (skenario 18)")
d.p("{g:w10} menguji pantulan saat tombol dilepas. Tidak ada pulsa `react_p` maupun `start_p` yang muncul.")
d.fig("g:w10", G + "w10-lepas.png", "Pantulan saat tombol dilepas (skenario 19 dan 20)")
d.h3("Reset di Tengah Permainan dan Skenario Acak")
d.p("Pada {g:w11}, reset yang aktif di tengah `S_GO` langsung mematikan LED GO dan mengosongkan penghitung.")
d.fig("g:w11", G + "w11-reset-go.png", "Reset saat `S_GO` (skenario 21)")
d.p("{g:w12} menampilkan dua dari 20 skenario acak. Jedanya berbeda, 3042 ms dan 3449 ms, yang menunjukkan LFSR menghasilkan jeda yang berubah-ubah. Dari 37 putaran yang direkam, jeda terpendek 2012 ms dan terpanjang 4004 ms, semuanya di dalam rentang spesifikasi.")
d.fig("g:w12", G + "w12-acak.png", "Dua skenario acak (skenario 22 dan 41)")
d.h2("Uji Kualitas Testbench")
d.p("Testbench yang selalu melaporkan PASS tidak berguna. Untuk memeriksanya, satu kesalahan disisipkan ke RTL setiap kali, lalu testbench dijalankan ulang. Hasilnya ada di {t:mutasi}.")
d.tab("t:mutasi", "Hasil penyisipan kesalahan", ["Kesalahan yang disisipkan", "Hasil"], [
    ["Kecurangan hanya dikenali saat tick", "Tertangkap"], ["Batas waktu 999 ms dihapus", "Tertangkap"], ["Pembagi clock kurang satu siklus", "Tertangkap"],
    ["Fase tick tidak disejajarkan saat GO", "Tertangkap"], ["Posisi tap LFSR salah", "Tertangkap"], ["Debounce dimatikan", "Awalnya lolos, tertangkap setelah skenario ditambah"]], [7.4, 6.6])
d.p("Kesalahan debounce awalnya lolos karena semua pantulan pada skenario lama terjadi saat FSM mengabaikan tombol itu, misalnya START yang dilepas di `S_WAIT`. Pantulan baru berbahaya kalau tombol dilepas pada state yang memperhatikannya: REACT di `S_WAIT` terbaca curang, dan START di `S_RESULT` memulai putaran baru. Skenario 19 dan 20 ditambahkan untuk menutup celah tersebut.")
d.h2("Uji pada Clock Hardware dan Wrapper")
ujic, ujiw = rd("docs/bukti/uji-clock.log"), rd("docs/bukti/uji-wrapper.log")
assert all(u.strip().endswith("HASIL AKHIR: PASS") and "FAIL" not in u for u in (ujic, ujiw)) and "jeda 2019 ms = 100950001 siklus" in ujic
d.p("Testbench utama memakai 10 siklus per milidetik supaya simulasi cepat. Dua uji berikut memeriksa bagian yang tidak tercakup olehnya, yaitu nilai 50.000 siklus per milidetik yang dipakai hardware dan wrapper Basys-3. {t:tambahan} merangkum hasilnya.")
d.tab("t:tambahan", "Uji pada clock hardware dan wrapper", ["Uji", "Yang diperiksa", "Hasil"], [
    ["Core, 50.000 siklus per ms", "Jeda acak 2019 ms berlangsung 100.950.001 siklus, sesuai perhitungan", "PASS"],
    ["Core, 50.000 siklus per ms", "REACT pada 215 ms menampilkan 215", "PASS"],
    ["Wrapper, lewat pin board", "MMCM menghasilkan periode 20 ns, reset menampilkan `---`", "PASS"],
    ["Wrapper, lewat pin board", "REACT saat menunggu menyalakan LED 15 sampai 12 dan menampilkan `Err`", "PASS"],
    ["Wrapper, lewat pin board", "LED 7 sampai 0 menyala saat GO, REACT setelah 12,5 ms menampilkan 012", "PASS"]], [4.2, 7.8, 2.0], center=(2,))
d.p("Uji wrapper memakai dua penyederhanaan. Model MMCM sangat lambat disimulasikan, sehingga setelah MMCM terkunci dan periodenya diperiksa, clock 50 MHz diberikan oleh testbench. Jeda acak juga dipendekkan menjadi 20 ms, karena jeda penuh sudah diperiksa pada uji core.")
d.h2("Hasil Implementasi FPGA")
d.p("{t:fpga} merangkum laporan Vivado setelah *place and route*. Semua batas waktu terpenuhi dan DRC Vivado tidak menemukan masalah.")
d.tab("t:fpga", "Hasil implementasi untuk target Basys-3 setelah *place and route*", ["Butir", "Core", "Seluruh rancangan"], [
    ["LUT", "113", "122 (0,59%)"], ["Flip-flop", "106", "126 (0,30%)"], ["Block RAM dan DSP", "0", "0"], ["MMCM", "0", "1"],
    ["Setup slack terburuk", "", "+13,913 ns"], ["Hold slack terburuk", "", "+0,174 ns"], ["Daya di chip", "", "0,184 W"]], [5.4, 3.6, 5.0], center=(1, 2))
d.para(d.inline("Frekuensi maksimum core di FPGA adalah:"), "BodyText", "<w:keepNext/>")
d.eq("f maks", "1", "20 ns - 13,913 ns", " = 164 MHz")
d.p("Core memakai 106 flip-flop, padahal RTL hanya punya 96 bit register. Setelah sintesis jumlahnya memang tepat 96. Pada tahap optimasi, Vivado menggandakan register LED karena wrapper menyambungkannya ke banyak pin: `led_go` ke 8 LED menghasilkan 7 salinan, dan `led_foul` ke 4 LED menghasilkan 3 salinan. Totalnya 10.",
    "Jalur kritis berjalan dari digit puluhan BCD ke pembagi clock melalui empat tingkat LUT. Dari total 6,063 ns, 77% adalah waktu di kawat dan hanya 23% di logika.")
d.h2("Hasil Demo")
d.p("Board Basys-3 tidak tersedia, sehingga demo dilakukan di DESim. {g:desim} memperlihatkan empat keadaan alat saat dimainkan. Delapan LED kanan adalah GO dan dua LED kiri adalah FOUL.")
d.fig("g:desim", f"{ROOT}/docs/bukti/31-desim-empat-keadaan.png", "Empat keadaan alat di DESim")
d.p("Ketepatan waktunya diuji terpisah, tanpa jendela DESim. Sebuah program menggantikan DESim pada sambungan ke simulator yang sama, menekan tombol setelah selang tertentu, lalu membandingkan angka di layar dengan jam laptop. {t:demo} menunjukkan selisihnya di bawah 1 ms pada empat percobaan.")
m = re.findall(r"layar (\d+) ms, jam laptop ([\d.]+) ms", rd("docs/bukti/demo-uji-otomatis.log"))
assert len(m) == 4 and "SEMUA PASS" in rd("docs/bukti/demo-uji-otomatis.log")
f1 = lambda x: f"{x:.1f}".replace(".", ",")
d.tab("t:demo", "Ketepatan waktu demo", ["Percobaan", "Angka di layar", "Jam laptop", "Selisih"],
      [[i + 1, f"{a} ms", f"{f1(float(b))} ms", f"{f1(abs(int(a) - float(b)))} ms"] for i, (a, b) in enumerate(m)], [3.0, 3.8, 3.8, 3.4], center=range(4))
d.p("Program yang sama juga memastikan curang menghasilkan `Err`, putaran tanpa REACT berhenti di 999, dan reset mengembalikan `---`. Hasil ini mengukur ketepatan rangkaian dan simulasi. Saat dimainkan orang, jeda mouse dan layar ikut terukur, sehingga angkanya bisa lebih besar daripada di board sungguhan.")

d.h2("Analisis PPA dari Log LibreLane")
d.p("Seluruh angka pada bagian ini berasal dari run akhir LibreLane, kecuali disebut lain. {g:gds} memperlihatkan layout yang dihasilkan.")
d.fig("g:gds", f"{ROOT}/docs/bukti/20-layout-gds.png", "Layout GDSII `reaction_core`, dirender dengan KLayout", 11.5)
d.h3("Hasil Signoff")
d.p("{t:signoff} menunjukkan layout bersih dari pelanggaran DRC dan LVS.")
d.tab("t:signoff", "Hasil signoff", ["Pemeriksaan", "Hasil"], [
    ["DRC (Magic, KLayout, dan router)", "0 pelanggaran"], ["LVS", "Cocok, 0 perbedaan"], ["Antenna", "0 pelanggaran"], ["XOR layout Magic dan KLayout", "0 perbedaan"],
    ["Setup dan hold di 9 corner", "Terpenuhi, tidak ada slack negatif"], ["Slew dan kapasitansi maksimum", "0 pelanggaran"], ["Fanout maksimum", "1 pelanggaran"]], [7.4, 6.6])
d.p("Satu pelanggaran fanout tersisa pada `clkbuf_0_clk`, yaitu akar pohon clock yang menggerakkan 16 buffer cabang, sedangkan batasnya 10. Sel ini dibuat oleh tahap pohon clock, bukan oleh RTL. Karena slew dan kapasitansinya memenuhi batas, pelanggaran ini tidak memengaruhi fungsi.")

d.h3("Jumlah dan Jenis Sel")
cells = re.findall(r"^\s+(\d+)\s+([\d.E+]+)\s+sky130_fd_sc_hd__(\w+)", rd("librelane/hasil/laporan/yosys-stat.rpt"), re.M)
def group(n):
    if n.startswith(("dfrtp", "dfstp")): return "Flip-flop (`dfrtp`, `dfstp`)"
    if n.startswith(("buf", "inv")): return "Buffer dan inverter"
    if n.startswith(("xor", "xnor")): return "XOR dan XNOR"
    if n.startswith("mux"): return "Multiplekser"
    if n.startswith(("nand", "nor")): return "NAND dan NOR"
    if n.startswith(("and", "or")): return "AND dan OR"
    return "Gerbang gabungan (AOI, OAI, dan sejenisnya)"
agg = {}
seq = float(re.search(r"sequential elements: ([\d.]+)", rd("librelane/hasil/laporan/yosys-stat.rpt"))[1])
cells = [(c, f"{seq - 236.477:.3f}" if n == "dfrtp_1" else a, n) for c, a, n in cells]   # log membulatkan sel ini ke 2.23E+03
for c, a, n in cells:
    g = agg.setdefault(group(n), [0, 0.0]); g[0] += int(c); g[1] += float(a)
N, A = sum(v[0] for v in agg.values()), sum(v[1] for v in agg.values())
assert N == 523 and abs(A - 5465.24) < 8, (N, A)
ribu = lambda x: f"{x:,.0f}".replace(",", ".")
d.p("{t:sel} mengelompokkan 523 sel hasil sintesis Yosys menurut jenisnya. Rincian per nama sel ada di Lampiran D.")
d.tab("t:sel", "Statistik sel hasil sintesis", ["Jenis sel", "Jumlah", "Luas (µm²)", "Porsi luas"],
      [[k, v[0], ribu(v[1]), f"{v[1] / A * 100:.0f}%"] for k, v in sorted(agg.items(), key=lambda x: -x[1][1])] + [["**Total**", f"**{N}**", "**5.465**", "**100%**"]],
      [7.0, 2.2, 2.6, 2.2], center=(1, 2, 3))
d.p("Flip-flop hanya 98 dari 523 sel, tetapi menempati 45% luas. Satu `dfrtp_1` berukuran 25 µm², sekitar tujuh kali gerbang `nand2_1`. Artinya, cara paling efektif mengecilkan rancangan ini adalah mengurangi register, bukan menyederhanakan gerbang.",
    "Jumlah flip-flop 98 berasal dari 96 bit register RTL ditambah 2. Yosys mengubah FSM dari 3 bit biner menjadi 5 bit one-hot.",
    "Alur LibreLane meratakan hierarki, sehingga luas tiap modul tidak terlihat di lognya. {t:luasmodul} dibuat dengan sintesis Yosys terpisah tanpa perataan. Totalnya berbeda, yaitu 405 sel dan 4.300 µm², karena skrip optimasinya berbeda, tetapi perbandingan antarmodulnya tetap berguna.")
d.tab("t:luasmodul", "Luas per modul RTL (sintesis terpisah)", ["Modul", "Jumlah", "Sel per modul", "Luas total (µm²)", "Porsi"], [
    ["`reaction_core` (FSM, jeda, register keluaran)", "1", "149", "1.690", "39%"], ["`tick_gen`", "1", "64", "678", "16%"], ["`bcd_counter3`", "1", "58", "578", "13%"],
    ["`btn_cond`", "2", "23", "538", "13%"], ["`lfsr16`", "1", "19", "437", "10%"], ["`seg7`", "3", "23", "379", "9%"]], [5.6, 1.7, 2.2, 2.7, 1.8], center=(1, 2, 3, 4))
d.p("**Bagian RTL yang menghasilkan sel paling banyak** adalah modul puncak, terutama karena penghitung jeda 12 bit dan 23 register keluaran.")

d.h3("Ukuran Die dan Area")
d.p("{t:area} memuat ukuran akhir layout.")
d.tab("t:area", "Ukuran dan kepadatan layout", ["Butir", "Nilai"], [
    ["Ukuran die", "115,59 × 126,31 µm"], ["Luas die", "14.600 µm²"], ["Luas core", "10.793 µm²"], ["Luas sel standar", "7.083 µm²"], ["Utilisasi akhir", "65,6%"],
    ["Sel standar", "821"], ["Panjang kawat", "11.683 µm"], ["Via", "4.412"]], [6.0, 8.0])
d.p("Jumlah sel naik dari 523 setelah sintesis menjadi 821 pada layout. {t:kelas} menunjukkan asal tambahannya.")
d.tab("t:kelas", "Sel standar pada layout akhir", ["Kelompok", "Jumlah", "Luas (µm²)"], [
    ["Gerbang logika", "367", "2.724"], ["Flip-flop", "98", "2.464"], ["Buffer perbaikan timing", "127", "947"], ["Buffer clock", "31", "478"],
    ["Buffer dan inverter lain", "58", "295"], ["Sel tap", "140", "175"], ["**Total**", "**821**", "**7.083**"]], [7.0, 3.0, 4.0], center=(1, 2))
d.p("**Luas ditentukan oleh logika**, bukan oleh I/O atau routing. Pinnya hanya 27, dan routing selesai tanpa pelanggaran. Ukuran core mengikuti target utilisasi awal 50%, yang naik menjadi 65,6% setelah buffer dan pohon clock ditambahkan. Masih ada ruang untuk memperkecil die dengan menaikkan target utilisasi.")

d.h3("Frekuensi dan Jalur Kritis")
d.p("{t:sta} menunjukkan target 50 MHz terpenuhi di semua corner.")
d.tab("t:sta", "Hasil STA setelah routing", ["Corner", "Setup slack", "Slack antar-register", "Hold slack", "f maks"], [
    ["Tipikal (`nom_tt`)", "+14,33 ns", "+16,34 ns", "+0,32 ns", "273 MHz"], ["Lambat (`max_ss`)", "+12,77 ns", "+12,77 ns", "+0,88 ns", "138 MHz"],
    ["Cepat (`min_ff`)", "+14,82 ns", "+17,63 ns", "+0,11 ns", "422 MHz"]], [3.8, 2.4, 3.2, 2.3, 2.3], center=(1, 2, 3, 4))
d.p("Rancangan yang aman harus memakai angka corner lambat, yaitu 138 MHz. Di corner tipikal, setup slack terburuk justru milik jalur dari pin `rst_n` ke flip-flop. Penyebabnya asumsi keterlambatan masukan 4 ns dan pohon buffer reset yang melayani 98 flip-flop.",
    "{t:kritis} merinci jalur kritis antar-register di corner lambat, dari `u_tick.cnt[7]` ke `tens[2]`.")
d.tab("t:kritis", "Jalur kritis antar-register di corner lambat", ["Bagian", "Sel", "Waktu (ns)"], [
    ["Clock sampai ke flip-flop asal", "2 × `clkbuf_16`", "0,87"], ["Keluaran flip-flop asal", "`dfrtp_1`", "0,87"], ["Pembanding `cnt == 49999`, bagian 1", "`nor4b_1`", "0,60"],
    ["Buffer perbaikan slew", "4 × `clkdlybuf4s25_1`", "2,26"], ["Pembanding, bagian 2", "`and4_1`, `buf_2`", "0,81"], ["Pengaktif penghitung dan pembawa BCD", "`nand3_1`, `buf_2`, `or4_1`", "1,97"],
    ["Penentu digit puluhan", "`a21oi_2`", "0,28"], ["**Total sampai flip-flop tujuan**", "", "**7,67**"]], [6.8, 4.6, 2.6], center=(2,))
d.p("Dalam bahasa RTL, pembagi clock dibandingkan dengan 49.999, hasilnya menjadi `tick`, lalu `tick` menentukan apakah digit puluhan bertambah. Pembandingan 16 bit dan rambatan pembawa BCD terjadi dalam satu siklus. Kalau clock perlu lebih tinggi, `tick` cukup disimpan dulu di satu flip-flop. Jalurnya terpotong dua, dengan akibat penghitungan bergeser satu siklus.")

d.h3("Konsumsi Daya")
d.p("{t:daya} merinci daya menurut kelompok sel.")
d.tab("t:daya", "Daya di corner tipikal", ["Kelompok", "Internal (mW)", "Switching (mW)", "Total (mW)", "Porsi"], [
    ["Jaringan clock", "0,157", "0,084", "0,241", "50,8%"], ["Flip-flop", "0,203", "0,005", "0,208", "43,9%"], ["Logika kombinasional", "0,012", "0,013", "0,025", "5,3%"],
    ["**Total**", "**0,371**", "**0,102**", "**0,474**", "**100%**"]], [4.4, 2.5, 2.7, 2.4, 2.0], center=(1, 2, 3, 4))
d.p("**Jaringan clock dan flip-flop memakai hampir 95% daya**. Clock berdetak 50 juta kali per detik, sedangkan sebagian besar register hanya berubah sekali per milidetik atau lebih jarang. Daya bocor di corner tipikal hanya 4,5 nW. Di corner lambat yang bersuhu 100 °C naik menjadi 4,3 µW, sekitar 1% dari total.",
    "Daya total di corner lambat adalah 0,380 mW dan di corner cepat 0,555 mW. Semua nilai ini memakai perkiraan aktivitas sinyal bawaan OpenSTA, bukan rekaman simulasi. *Clock gating*, yaitu mematikan clock untuk register yang tidak berubah, menjadi cara yang paling menjanjikan untuk menurunkannya.")

d.h3("Perbaikan dari Run Pertama")
d.p("Run pertama lolos DRC, LVS, dan timing, tetapi punya 55 pelanggaran slew di corner lambat, dengan nilai terburuk 0,84 ns dari batas 0,75 ns. Semuanya berasal dari lima net yang masing-masing digerakkan satu `buf_1` dengan 10 beban. Setelah tiga parameter perbaikan pada {t:config} ditambahkan, pelanggarannya habis, seperti pada {t:banding}.")
d.tab("t:banding", "Perbandingan run pertama dan run akhir", ["Butir", "Run pertama", "Run akhir"], [
    ["Pelanggaran slew", "55", "0"], ["Sel standar", "785", "821"], ["Luas sel", "6.837 µm²", "7.083 µm² (+3,6%)"],
    ["Slack antar-register, corner lambat", "+14,03 ns", "+12,77 ns"], ["Daya tipikal", "0,475 mW", "0,474 mW"]], [6.4, 3.4, 4.2], center=(1, 2))
d.p("Perbaikan ini ada harganya. Alat menambah 36 sel, dan empat buffer di jalur kritis menyumbang 2,26 ns. Pada 50 MHz slack masih longgar, sehingga pertukaran ini menguntungkan. Pada target clock yang jauh lebih tinggi, keputusan yang sama bisa merugikan.")

d.h2("Perbandingan FPGA dan ASIC")
d.p("{t:fpgaasic} membandingkan kedua implementasi dari kode RTL yang sama.")
d.tab("t:fpgaasic", "Perbandingan implementasi FPGA dan ASIC", ["Metrik", "FPGA Basys-3", "ASIC Sky130"], [
    ["Proses", "28 nm", "130 nm"], ["Logika core", "113 LUT", "367 gerbang, ditambah buffer"], ["Flip-flop core", "106", "98"], ["Pengodean FSM", "Biner 3 bit", "One-hot 5 bit"],
    ["f maks, corner lambat", "164 MHz", "138 MHz"], ["Slack 50 MHz, corner lambat", "+13,91 ns", "+12,77 ns"], ["Luas", "0,59% LUT chip", "0,0146 mm²"],
    ["Daya", "184 mW, seluruh chip", "0,474 mW, core saja"], ["Berkas hasil", "Bitstream `.bit`", "Layout `.gds`"], ["Mengubah rancangan", "Sintesis ulang dalam hitungan menit", "Fabrikasi ulang"]], [4.6, 4.6, 4.8], center=(1, 2))
d.p("**Kecepatan.** Hasilnya berdekatan, padahal FPGA memakai proses yang jauh lebih baru. Keuntungan transistor yang lebih kecil habis di kawat dan sakelar yang menghubungkan blok logika, yaitu 77% dari waktu jalur kritis. Pada ASIC, kawatnya pendek karena sel ditempatkan khusus untuk rancangan ini, tetapi buffer perbaikan slew menambah 2,26 ns di jalur kritis. Tanpa perbaikan itu, yaitu pada run pertama, frekuensinya sekitar 167 MHz.",
    "**Jalur kritis.** Kedua alat menunjuk bagian yang sama, yaitu hubungan pembagi clock dengan penghitung BCD, tetapi arahnya berlawanan. Di ASIC, `tick` menentukan digit puluhan. Di FPGA, digit puluhan ikut menentukan `at_max`, lalu FSM, lalu pengosongan pembagi clock.",
    "**Daya.** Angka totalnya tidak bisa dibandingkan langsung. Dari 184 mW di FPGA, 106 mW dipakai MMCM, 72 mW adalah daya statis chip, dan 5 mW dipakai I/O. Logika, sinyal, dan clock masing-masing di bawah 1 mW. FPGA menanggung infrastruktur yang tetap ada sekecil apa pun rancangannya, sedangkan ASIC hanya berisi yang diperlukan.",
    "**Pemilihan.** Untuk prototipe dan jumlah sedikit, FPGA lebih masuk akal karena bisa diubah kapan saja tanpa biaya fabrikasi. ASIC lebih tepat untuk produksi massal atau alat bertenaga baterai. Dengan luas 0,0146 mm², rangkaian ini lebih cocok menjadi blok kecil di dalam chip lain daripada chip tersendiri.")

# ====================================================================== BAB VII
d.h1("Kesimpulan dan Saran")
d.h2("Kesimpulan")
d.numbered(["Core pengukur waktu reaksi berhasil dirancang dalam SystemVerilog tanpa primitif vendor, dengan FSM lima state, jeda acak 2000 sampai 4047 ms, dan resolusi 1 ms. Dari tombol ditekan sampai FSM berpindah state paling lama 60 ns.",
            "Core lolos 41 skenario uji dengan 1.278.719 siklus yang dibandingkan tanpa selisih, dan semua transisi FSM tercakup. Uji penyisipan kesalahan menemukan satu celah di testbench, yang kemudian ditutup dengan dua skenario tambahan.",
            "Core yang sama diimplementasikan di FPGA Artix-7 dengan 113 LUT, 106 flip-flop, dan frekuensi maksimum 164 MHz. Alat juga berjalan di emulator DESim. Pada uji otomatis dengan simulasi yang sama, angkanya berselisih di bawah 1 ms dari jam laptop.",
            "Layout Sky130 yang dihasilkan lolos DRC dan LVS serta memenuhi target 50 MHz di sembilan corner. Luas die 14.600 µm², frekuensi maksimum 138 MHz di corner lambat, dan daya 0,474 mW di corner tipikal. Flip-flop adalah penyumbang luas terbesar saat sintesis (45%), sedangkan clock dan flip-flop menentukan daya.",
            "Frekuensi FPGA dan ASIC berdekatan. Perbedaan terbesarnya ada pada daya dan biaya perubahan: FPGA mudah diubah tetapi menanggung daya infrastruktur chip, sedangkan ASIC hemat daya tetapi tidak bisa diubah setelah dibuat."])
d.h2("Saran")
d.bullets(["Menguji bitstream di board Basys-3 dan membandingkan hasilnya dengan alat ukur waktu lain.",
           "Menyimulasikan netlist hasil layout beserta data waktunya untuk melengkapi pemeriksaan LVS.",
           "Menerapkan clock gating pada register yang jarang berubah, karena clock dan flip-flop memakai hampir 95% daya.",
           "Menyimpan rata-rata atau hasil terbaik dari beberapa putaran supaya alat lebih berguna bagi pengguna."])

# ====================================================================== pustaka
d.h0("Daftar Pustaka")
for i, t in enumerate([
    "R. J. Kosinski, “A Literature Review on Reaction Time,” Clemson University, 2008.",
    "*IEEE Standard for SystemVerilog: Unified Hardware Design, Specification, and Verification Language*, IEEE Std 1800-2017, 2018.",
    "D. M. Harris dan S. L. Harris, *Digital Design and Computer Architecture*, edisi ke-2. Morgan Kaufmann, 2012.",
    "P. Alfke, “Efficient Shift Registers, LFSR Counters, and Long Pseudo-Random Sequence Generators,” Xilinx Application Note XAPP052, 1996.",
    "C. E. Cummings, “Clock Domain Crossing (CDC) Design & Verification Techniques Using SystemVerilog,” dalam *SNUG Boston*, 2008.",
    "J. G. Ganssle, “A Guide to Debouncing,” The Ganssle Group. [Daring]. Tersedia: http://www.ganssle.com/debouncing.htm",
    "N. H. E. Weste dan D. M. Harris, *CMOS VLSI Design: A Circuits and Systems Perspective*, edisi ke-4. Addison-Wesley, 2011.",
    "SkyWater Technology dan Google, “SkyWater SKY130 PDK Documentation.” [Daring]. Tersedia: https://skywater-pdk.readthedocs.io",
    "“LibreLane Documentation.” [Daring]. Tersedia: https://librelane.readthedocs.io",
    "M. Shalan dan T. Edwards, “Building OpenLANE: A 130nm OpenROAD-based Tapeout-Proven Flow,” dalam *Proc. IEEE/ACM ICCAD*, 2020.",
    "C. Wolf, “Yosys Open SYnthesis Suite.” [Daring]. Tersedia: https://yosyshq.net/yosys/",
    "T. Ajayi dkk., “Toward an Open-Source Digital Flow: First Learnings from the OpenROAD Project,” dalam *Proc. Design Automation Conference (DAC)*, 2019.",
    "AMD, “7 Series FPGAs Configurable Logic Block User Guide,” UG474. [Daring]. Tersedia: https://docs.amd.com/v/u/en-US/ug474_7Series_CLB",
    "AMD, “7 Series FPGAs Clocking Resources User Guide,” UG472. [Daring]. Tersedia: https://docs.amd.com/v/u/en-US/ug472_7Series_Clocking",
    "Digilent, “Basys 3 Reference Manual.” [Daring]. Tersedia: https://digilent.com/reference/programmable-logic/basys-3/reference-manual",
    "FPGAcademy, “DESim.” [Daring]. Tersedia: https://github.com/fpgacademy/DESim"]):
    d.para(d.inline(f"[{i + 1}]\u2002{t}"), "Pustaka")
d.section()

# ====================================================================== lampiran
def lampiran(judul, berkas):
    d.h0(judul)
    for f in berkas:
        d.para(d.inline(f), "SubLampiran")
        d.listing(rd(f))
lampiran("Lampiran A. Kode RTL Core", ["src/reaction_core.sv", "src/tick_gen.sv", "src/btn_cond.sv", "src/lfsr16.sv", "src/bcd_counter3.sv", "src/seg7.sv"])
lampiran("Lampiran B. Testbench dan Golden Model", ["tb/tb_reaction_core.sv", "tb/golden_model.py"])
lampiran("Lampiran C. Wrapper, Constraint, dan Konfigurasi LibreLane", ["librelane/config.json", "fpga/basys3_top.sv", "fpga/basys3.xdc", "demo/desim/top.sv"])
d.h0("Lampiran D. Daftar Sel Hasil Sintesis")
trip = [[f"`{n}`", c, a.replace(".", ",") if "E" not in a else ribu(float(a))] for c, a, n in cells]
half = (len(trip) + 1) // 2
trip += [["", "", ""]] * (2 * half - len(trip))
d.raw_table(["Sel", "Jumlah", "Luas (µm²)", "Sel", "Jumlah", "Luas (µm²)"], [trip[i] + trip[i + half] for i in range(half)], [5.0, 2.4, 3.2, 5.0, 2.4, 3.2], center=(1, 2, 4, 5))
d.h0("Lampiran E. Log Pengujian")
for f in ("docs/bukti/simulasi-xsim.log", "docs/bukti/uji-clock.log", "docs/bukti/uji-wrapper.log", "docs/bukti/uji-mutasi.log"):
    d.para(d.inline(f), "SubLampiran")
    d.listing("\n".join(l for l in rd(f).split("\n") if re.match(r"PASS|HASIL|Cakupan|Skenario|\s+\w+\s+->|\w+: (LOLOS|TERTANGKAP)", l)))
d.section(landscape=True, last=True)
d.save("Laporan-Tugas-Besar.docx", JUDUL, "Andi Valent Frandira; Muhammad Haiqal")
print("gambar", len(d.media), "| tabel+gambar", len(d.labels), "| skenario", len(rows))
