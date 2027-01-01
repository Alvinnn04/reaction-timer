#!/usr/bin/env bash
# Uji tambahan dengan XSim (Git Bash): clock asli, wrapper Basys-3, dan penyisipan kesalahan.
# Pakai: uji-tambahan.sh clock | wrapper | mutasi
set -eu
R="$(cd "$(dirname "$0")/.." && pwd)"; B="${VIVADO_BIN:-/c/AMDDesignTools/2025.2/Vivado/bin}"
W="$(cygpath -u "$TEMP")/rt_$1"; mkdir -p "$W"; cd "$W"
x() { "$B/$1.bat" "${@:2}" </dev/null; }
jalan() { # folder top sumber...
  mkdir -p "$1"; (cd "$1"; x xvlog --nolog -sv "${@:3}" >c.log 2>&1 && x xelab --nolog -timescale 1ns/1ps "$2" -s s -O3 >e.log 2>&1 && x xsim s --nolog -R) ; }
cp "$R"/src/*.sv "$R"/tb/*.sv "$R"/fpga/*.sv "$R"/fpga/sim/*.sv .
S="../tick_gen.sv ../btn_cond.sv ../lfsr16.sv ../bcd_counter3.sv ../seg7.sv ../reaction_core.sv"
case "$1" in
clock) jalan k tb_clock_asli $S ../tb_clock_asli.sv | grep --line-buffered -E "PASS|FAIL|ERROR" ;;
wrapper)
  mkdir -p k; cd k; cp -f "$(dirname "$B")/data/verilog/src/glbl.v" .
  x xvlog --nolog -sv $S ../basys3_top.sv ../tb_basys3_top.sv >c.log; x xvlog --nolog glbl.v >>c.log
  x xelab --nolog -timescale 1ns/1ps -L unisims_ver tb_basys3_top glbl -s s -O3 >e.log
  x xsim s --nolog -R | grep --line-buffered -E "PASS|FAIL|ERROR" ;;
mutasi)
  python "$R/tb/golden_model.py" 10 . >/dev/null
  m() { # nama berkas lama baru
    mkdir -p "$1"; cp stim.txt expect.txt marks.txt ./*.sv "$1/"
    python - "$1/$2" "$3" "$4" <<'P'
import sys
f, a, b = sys.argv[1:]; s = open(f, encoding="utf8").read(); assert s.count(a) == 1, (f, a)
open(f, "w", encoding="utf8").write(s.replace(a, b))
P
    jalan "$1" tb_reaction_core tick_gen.sv btn_cond.sv lfsr16.sv bcd_counter3.sv seg7.sv reaction_core.sv tb_reaction_core.sv >"$1/h.log" 2>&1 || true
    if grep -q "^HASIL AKHIR: PASS" "$1/h.log"; then echo "$1: LOLOS"
    elif grep -q "^HASIL AKHIR: FAIL" "$1/h.log"; then echo "$1: TERTANGKAP, $(grep -c ^FAIL "$1/h.log") skenario gagal, pertama: $(grep -m1 ^FAIL "$1/h.log" | awk '{print $2}')"
    else echo "$1: TIDAK JALAN"; fi; }
  m tanpa_mutasi reaction_core.sv "bebas glitch." "bebas glitch" &
  m curang_hanya_saat_tick reaction_core.sv "if (react_p)             next_state = S_FOUL" "if (react_p && tick)     next_state = S_FOUL" &
  m batas_999_dihapus reaction_core.sv "react_p || at_max" "react_p" & wait
  m pembagi_kurang_satu tick_gen.sv "CLKS_PER_MS - 1" "CLKS_PER_MS - 2" &
  m fase_tidak_disejajarkan reaction_core.sv "begin_wait || begin_go" "begin_wait" & 
  m tap_lfsr_salah lfsr16.sv "q[10]};" "q[9]};" & wait
  m debounce_dimatikan btn_cond.sv "W'(LOCK_MS);" "'0;" & wait ;;
esac
