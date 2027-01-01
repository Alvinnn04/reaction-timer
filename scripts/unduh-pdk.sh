#!/bin/bash
V=18519922fbe66f4bb44388c662ab9bb1daa19f53; D=~/pdk-dl/sky130-$V; mkdir -p $D; cd $D
U=https://github.com/fossi-foundation/ciel-releases/releases/download/sky130-$V
for f in common sky130_fd_pr sky130_fd_pr_reram sky130_ml_xx_hd sky130_fd_sc_hd sky130_fd_io sky130_fd_sc_hvl sky130_sram_macros; do echo $f.tar.zst; done |
 xargs -P 4 -I{} sh -c 'for i in $(seq 1 40); do curl -fsSL -C - --connect-timeout 15 --speed-limit 1000 --speed-time 30 -o {} '$U'/{} && exit 0; r=$?; [ $r = 33 ] && exit 0; sleep 3; done; echo "GAGAL {}"'
echo SELESAI-UNDUH; ls -l
