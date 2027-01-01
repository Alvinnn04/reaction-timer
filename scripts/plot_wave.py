#!/usr/bin/env python3
"""Gambar potongan waveform dari berkas VCD: plot_wave.py in.vcd out.png t0 t1 judul  (siklus clock)"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

vcd, out, t0, t1, title = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
WANT = ["rst_n", "btn_start", "btn_react", "start_p", "react_p", "state", "delay_ms",
        "led_go", "led_foul", "hundreds", "tens", "ones"]
STATES = {0: "IDLE", 1: "WAIT", 2: "GO", 3: "RESULT", 4: "FOUL"}
ids, scope, hist, t = {}, [], {}, 0
for line in open(vcd):
    p = line.split()
    if not p: continue
    if p[0] == "$scope": scope.append(p[2])
    elif p[0] == "$upscope": scope.pop()
    elif p[0] == "$var":
        if scope[-1] == "dut" and p[4] in WANT and p[4] not in ids.values(): ids[p[3]] = p[4]
    elif p[0][0] == "#": t = int(p[0][1:])
    elif p[0][0] in "bB" and p[1] in ids: hist.setdefault(ids[p[1]], []).append((t, p[0][1:]))
    elif p[0][0] in "01xz" and p[0][1:] in ids: hist.setdefault(ids[p[0][1:]], []).append((t, p[0][0]))
CYC = 20000                                           # ps per siklus (50 MHz)
names = [n for n in WANT if n in hist]
fig, ax = plt.subplots(figsize=(12, 0.48 * len(names) + 1.1))
for row, n in enumerate(names):
    y = len(names) - 1 - row
    ev = [(a / CYC, v) for a, v in hist[n]]
    seg = []
    for i, (a, v) in enumerate(ev):
        b = ev[i + 1][0] if i + 1 < len(ev) else t1
        if b > t0 and a < t1: seg.append((max(a, t0), min(b, t1), v))
    bus = n in ("state", "delay_ms", "hundreds", "tens", "ones")
    for a, b, v in seg:
        val = int(v, 2) if set(v) <= {"0", "1"} else None
        if bus:
            ax.plot([a, b, b, a, a], [y + .1, y + .1, y + .75, y + .75, y + .1], color="#1f5fa8", lw=.8)
            txt = "x" if val is None else STATES.get(val, str(val)) if n == "state" else str(val)
            if (b - a) > (t1 - t0) * .013 * max(len(txt), 1): ax.text((a + b) / 2, y + .42, txt, ha="center", va="center", fontsize=8)
        elif val is not None:
            h = y + .1 + .65 * val
            ax.plot([a, b], [h, h], color="#1b7f3b", lw=1.3)
            if b < t1: ax.plot([b, b], [y + .1, y + .75], color="#1b7f3b", lw=1)
ax.set_yticks([len(names) - 1 - i + .4 for i in range(len(names))], names, fontfamily="monospace", fontsize=9)
ax.set_xlim(t0, t1); ax.set_ylim(-.1, len(names)); ax.set_xlabel("siklus clock (simulasi: 10 siklus = 1 ms)")
ax.set_title(title, fontsize=11); ax.spines[["top", "right", "left"]].set_visible(False); ax.tick_params(axis="y", length=0)
fig.tight_layout(); fig.savefig(out, dpi=150)
