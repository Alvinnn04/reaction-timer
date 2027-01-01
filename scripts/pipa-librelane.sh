#!/bin/bash
# Tunggu unduhan -> verifikasi -> pasang PDK -> tes bawaan -> core
V=18519922fbe66f4bb44388c662ab9bb1daa19f53; D=~/pdk-dl/sky130-$V; M=/tmp/cermin
NS() { nix-shell ~/librelane/shell.nix --run "$1"; }
step() { echo; echo "=== $1 | $(date '+%F %T') | disk sisa $(df -h --output=avail / | tail -1)"; }
step "tunggu unduhan"; while ! grep -q SELESAI-UNDUH ~/pdk-dl.log; do sleep 5; done
grep GAGAL ~/pdk-dl.log && exit 10
step "verifikasi sha256"; (cd $D && sha256sum -c /tmp/SHA256) || exit 11
step "pasang PDK"; mkdir -p $M/sky130/$V; cp /tmp/manifest-lokal.json $M/sky130/$V/manifest.json; ln -sfn $D $M/f
python3 -m http.server 8765 --bind 127.0.0.1 -d $M > /tmp/http.log 2>&1 & H=$!; sleep 1
NS "ciel enable --pdk-family sky130 --data-source static-web:http://127.0.0.1:8765 $V"; r=$?; kill $H
[ $r = 0 ] || exit 12
rm -rf ~/pdk-dl $M; du -sh ~/.ciel
step "tes bawaan"; cd ~; NS "librelane --log-level ERROR --condensed --smoke-test"; r=$?; echo "SMOKE EXIT $r"; [ $r = 0 ] || exit 13
step "core reaction_core"; cd ~/reaction-timer/librelane
NS "librelane --run-tag awal --condensed config.json"; r=$?; echo "CORE EXIT $r"; [ $r = 0 ] || exit 14
step "PIPA SELESAI"
