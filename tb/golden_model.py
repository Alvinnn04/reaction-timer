#!/usr/bin/env python3
"""Golden model pengukur waktu reaksi.

Model ditulis dari spesifikasi, bukan dari RTL: jeda dan waktu reaksi dihitung
dari selisih cap waktu, bukan dari register pencacah. Hasilnya tiga berkas:
  stim.txt    siklus rst_n start react
  expect.txt  siklus led_go led_foul seg_ratusan seg_puluhan seg_satuan
  marks.txt   siklus nama_skenario tampilan_akhir
"""
import random
import sys

N = int(sys.argv[1]) if len(sys.argv) > 1 else 10     # siklus per ms
OUT = sys.argv[2] if len(sys.argv) > 2 else "."
LOCK_MS, DELAY_MIN = 10, 2000
SEG = dict(zip("0123456789-Er ", [0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D,
                                  0x07, 0x7F, 0x6F, 0x40, 0x79, 0x50, 0x00]))


class Button:
    def __init__(self):
        self.hist, self.level, self.ticks_left = [0, 0], 0, 0

    def step(self, pin, tick):
        """Kembalikan True bila penekanan diterima pada siklus ini."""
        seen = self.hist.pop(0)           # nilai pin dua siklus lalu
        self.hist.append(pin)
        if seen != self.level and self.ticks_left == 0:
            self.level, self.ticks_left = seen, LOCK_MS
            return seen == 1
        if tick and self.ticks_left:
            self.ticks_left -= 1
        return False


class Model:
    def __init__(self):
        self.t, self.pins, self.rst_n = 0, [0, 0], 0
        self.stim, self.expect, self.marks = [], [], []
        self.last_out = None
        self.power_on()

    def power_on(self):
        self.state, self.shown = "IDLE", "---"
        self.lfsr, self.phase0 = 0xACE1, self.t
        self.btn = [Button(), Button()]
        self.go_at = self.go_t = None
        self.out = (0, 0, "   ")

    def drive(self, start=None, react=None, rst_n=None):
        if start is not None: self.pins[0] = start
        if react is not None: self.pins[1] = react
        if rst_n is not None: self.rst_n = rst_n
        self.stim.append((self.t, self.rst_n, *self.pins))
        if not self.rst_n: self.power_on()

    def step(self, n=1):
        for _ in range(n):
            self._cycle()

    def _cycle(self):
        t = self.t
        if self.rst_n:
            tick = (t - self.phase0) % N == N - 1
            start = self.btn[0].step(self.pins[0], tick)
            react = self.btn[1].step(self.pins[1], tick)
            nxt_out = (int(self.state == "GO"), int(self.state == "FOUL"), self.shown)
            self._rules(t, start, react)
            fb = 0
            for tap in (16, 14, 13, 11):
                fb ^= self.lfsr >> (tap - 1)
            self.lfsr = ((self.lfsr << 1) | (fb & 1)) & 0xFFFF
            self.out = nxt_out
        else:
            self.power_on()
            self.phase0 = t + 1
        self.t = t + 1
        if self.out != self.last_out:
            self.expect.append((self.t, *self.out))
            self.last_out = self.out

    def _rules(self, t, start, react):
        if self.state in ("IDLE", "RESULT", "FOUL"):
            if start:
                self.delay = DELAY_MIN + self.lfsr % 2048
                self.go_at = t + 1 + self.delay * N
                self.state, self.shown, self.phase0 = "WAIT", "   ", t + 1
        elif self.state == "WAIT":
            if react:
                self.state, self.shown = "FOUL", "Err"
            elif t == self.go_at:
                self.state, self.go_t, self.phase0 = "GO", t + 1, t + 1
        elif self.state == "GO":
            ms = (t - self.go_t) // N
            if react or ms >= 999:
                self.state, self.shown = "RESULT", f"{min(ms, 999):03d}"

    # ---------- alat bantu skenario ----------
    def press(self, which, hold=30, bounce=0):
        """Tekan lalu lepas; bounce = jumlah pantulan di tiap tepi."""
        for level in (1, 0):
            for _ in range(bounce):
                self.drive(**{which: level}); self.step(3)
                self.drive(**{which: 1 - level}); self.step(2)
            self.drive(**{which: level}); self.step(hold * N)

    def release(self, which, bounce):
        """Lepas tombol yang sedang ditahan, dengan pantulan."""
        for _ in range(bounce):
            self.drive(**{which: 0}); self.step(3)
            self.drive(**{which: 1}); self.step(3)
        self.drive(**{which: 0}); self.step(30 * N)

    def until(self, t):
        assert t >= self.t, "skenario mundur ke masa lalu"
        self.step(t - self.t)

    def begin(self, **kw):
        self.press("start", **kw)
        assert self.state == "WAIT"

    def react_at(self, cycle, **kw):
        """Penekanan diterima tepat pada siklus 'cycle' (2 siklus sinkronisasi)."""
        self.until(cycle - 2)
        self.press("react", **kw)

    def mark(self, name, want):
        self.step(3)
        assert self.shown == want, f"{name}: model {self.shown!r}, harapan {want!r}"
        self.marks.append((self.t, name, self.shown.replace(" ", "_")))

    def round_cycles(self, name, cycles, want, **kw):
        self.begin()
        self.react_at(self.go_at + 1 + cycles, **kw)
        self.mark(name, want)


def scenarios(m):
    m.step(5); m.drive(rst_n=1); m.step(5)
    m.mark("reset_ke_idle", "---")
    m.press("react");                      m.mark("react_diabaikan_di_idle", "---")
    m.round_cycles("normal_215ms", 215 * N + 3, "215")
    m.press("react");                      m.mark("react_diabaikan_di_result", "215")

    m.begin(); m.step(500 * N); m.press("react"); m.mark("curang_saat_menunggu", "Err")
    m.press("react");                      m.mark("react_diabaikan_di_foul", "Err")
    m.begin(); m.react_at(m.go_at);        m.mark("curang_siklus_terakhir", "Err")

    m.round_cycles("batas_0ms", 0, "000")
    m.round_cycles("batas_0ms_akhir", N - 1, "000")
    m.round_cycles("batas_1ms_awal", N, "001")
    m.round_cycles("batas_99ms_akhir", 100 * N - 1, "099")
    m.round_cycles("batas_100ms_awal", 100 * N, "100")
    m.round_cycles("batas_998ms_akhir", 999 * N - 1, "998")
    m.round_cycles("tepat_999ms", 999 * N, "999")
    m.begin(); m.until(m.go_at + 1100 * N); m.mark("batas_waktu_999ms", "999")

    m.begin(bounce=4); m.react_at(m.go_at + 1 + 321 * N, bounce=5)
    m.mark("tombol_memantul", "321")
    m.begin(); m.press("start"); m.until(m.go_at + 50 * N); m.press("start")
    m.react_at(m.go_at + 1 + 456 * N);     m.mark("start_diabaikan_saat_main", "456")
    m.drive(react=1); m.step(30 * N); m.begin()
    m.until(m.go_at + 20 * N); m.drive(react=0); m.step(30 * N)
    m.react_at(m.go_at + 1 + 780 * N);     m.mark("react_ditahan_sejak_awal", "780")

    # Pantulan saat tombol DILEPAS: tanpa debounce, ini terbaca sebagai tekanan.
    m.drive(react=1); m.step(30 * N); m.begin(); m.release("react", bounce=5)
    m.react_at(m.go_at + 1 + 234 * N);     m.mark("react_lepas_memantul_wait", "234")
    m.drive(start=1); m.step(30 * N); m.react_at(m.go_at + 1 + 345 * N); m.release("start", bounce=5)
    m.mark("start_lepas_memantul_hasil", "345")

    m.begin(); m.until(m.go_at + 40 * N); m.drive(rst_n=0); m.step(4)
    m.drive(rst_n=1); m.step(5);           m.mark("reset_saat_go", "---")

    rng = random.Random(48)
    for i in range(20):
        m.step(rng.randrange(1, 400))
        c = rng.randrange(0, 999 * N)
        m.round_cycles(f"acak_{i:02d}", c, f"{c // N:03d}", bounce=rng.randrange(4))


def main():
    m = Model()
    m.drive(rst_n=0)
    scenarios(m)
    with open(f"{OUT}/stim.txt", "w") as f:
        f.writelines("%d %d %d %d\n" % s for s in m.stim)
    with open(f"{OUT}/expect.txt", "w") as f:
        for t, go, foul, txt in m.expect:
            f.write("%d %d %d %02x %02x %02x\n" % (t, go, foul, *(SEG[c] for c in txt)))
    with open(f"{OUT}/marks.txt", "w") as f:
        f.writelines("%d %s %s\n" % x for x in m.marks)
    print(f"golden model: {len(m.marks)} skenario, {m.t} siklus, {N} siklus/ms")


if __name__ == "__main__":
    main()
