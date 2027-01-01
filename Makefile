SRC := $(wildcard src/*.sv)
N   ?= 10

.PHONY: sim sim-fast lint clean
sim: | build
	python3 tb/golden_model.py $(N) build
	iverilog -g2012 -Wall -P tb_reaction_core.CLKS_PER_MS=$(N) -s tb_reaction_core -o build/sim.vvp $(SRC) tb/tb_reaction_core.sv
	cd build && vvp sim.vvp $(if $(VCD),+vcd) | tee sim.log
	@grep -q "HASIL AKHIR: PASS" build/sim.log
# Testbench yang sama, dikompilasi Verilator (jauh lebih cepat, tanpa VCD).
sim-fast: | build
	python3 tb/golden_model.py $(N) build
	verilator --binary --timing -Wno-fatal -Wno-lint -Wno-style --timescale 1ns/1ps -GCLKS_PER_MS=$(N) \
	  --top-module tb_reaction_core --Mdir build/vl -o tb $(SRC) tb/tb_reaction_core.sv > build/vl.log
	cd build && ./vl/tb | tee sim-fast.log
	@grep -q "HASIL AKHIR: PASS" build/sim-fast.log
lint:
	verilator --lint-only -Wall --top-module reaction_core $(SRC)
build:
	mkdir -p build
clean:
	rm -rf build
