#!/usr/bin/env bash
# Persiapan VM untuk Tugas Besar Aplikasi Sistem Digital.
# Jalankan:  sudo bash ~/setup-librelane.sh
#
# 1. Menjadikan kernel 6.17.0-22 pilihan boot tetap (7.0.0-44 membuat layar macet)
# 2. Memasang alat simulasi: git, curl, make, Icarus Verilog, Verilator, GTKWave
# 3. Memasang Nix sesuai panduan resmi LibreLane
#
# Membatalkan bagian 1:
#   sudo rm /etc/default/grub.d/99-kernel-tubes.cfg && sudo update-grub
set -euo pipefail

KVER="6.17.0-22-generic"
CFG="/etc/default/grub.d/99-kernel-tubes.cfg"
SUB="Advanced options for Ubuntu"
ENTRY="Ubuntu, with Linux $KVER"

[ "$(id -u)" -eq 0 ] || { echo "Jalankan dengan: sudo bash $0"; exit 1; }

free_gb=$(df --output=avail -BG / | tail -1 | tr -dc '0-9')
[ "$free_gb" -ge 8 ] || { echo "Sisa disk hanya ${free_gb} GB, butuh minimal 8 GB."; exit 1; }

echo "== 1/3 Kernel $KVER sebagai pilihan boot =="
if [ -e "/boot/vmlinuz-$KVER" ]; then
  # Tandai 'manual' supaya kernel lama tidak dihapus oleh autoremove.
  dpkg -l | awk '/^ii/ && /6\.17\.0-22/{print $2}' | xargs apt-mark manual
  mkdir -p /etc/default/grub.d
  echo "GRUB_DEFAULT=\"$SUB>$ENTRY\"" > "$CFG"
  update-grub
  if grep -qF "submenu '$SUB'" /boot/grub/grub.cfg && grep -qF "menuentry '$ENTRY'" /boot/grub/grub.cfg; then
    echo "OK: boot berikutnya memakai $KVER"
  else
    rm -f "$CFG"; update-grub
    echo "PERINGATAN: nama menu tidak cocok, setelan boot dikembalikan."
  fi
else
  echo "PERINGATAN: kernel $KVER tidak ada, bagian ini dilewati."
fi

echo "== 2/3 Alat simulasi =="
apt-get -o DPkg::Lock::Timeout=180 update
apt-get -o DPkg::Lock::Timeout=180 install -y git curl make iverilog verilator gtkwave

echo "== 3/3 Nix =="
if [ -e /nix/var/nix/profiles/default/bin/nix ]; then
  echo "Nix sudah terpasang, dilewati."
else
  tmp=$(mktemp)
  curl --proto '=https' --tlsv1.2 -fsSL https://artifacts.nixos.org/nix-installer -o "$tmp"
  sh "$tmp" install --no-confirm --extra-conf "
    extra-substituters = https://nix-cache.fossi-foundation.org
    extra-trusted-public-keys = nix-cache.fossi-foundation.org:3+K59iFwXqKsL7BNu6Guy0v+uTlwsxYQxjspXzqLYQs=
    extra-experimental-features = nix-command flakes
"
  rm -f "$tmp"
fi

echo
echo "== Ringkasan =="
iverilog -V 2>/dev/null | head -1 || true
verilator --version
/nix/var/nix/profiles/default/bin/nix --version
df -h / | tail -1
echo "SELESAI"
