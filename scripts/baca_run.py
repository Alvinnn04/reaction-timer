#!/usr/bin/env python3
"""Ringkas satu run LibreLane: baca_run.py <folder run>"""
import collections, glob, json, re, sys
R = sys.argv[1]; m = json.load(open(R + "/final/metrics.json"))
g = lambda k: m.get(k)
print("== PPA"); 
for k in ("design__die__bbox design__die__area design__core__area design__instance__count__stdcell design__instance__area__stdcell "
          "design__instance__utilization route__wirelength route__vias power__internal__total power__switching__total power__leakage__total power__total "
          "design__instance__count__hold_buffer design__instance__count__setup_buffer clock__skew__worst_setup").split(): print(k, g(k))
print("== SIGNOFF")
for k in ("magic__drc_error__count klayout__drc_error__count route__drc_errors design__lvs_error__count antenna__violating__nets design__xor_difference__count "
          "design__max_slew_violation__count design__max_cap_violation__count design__max_fanout_violation__count timing__setup__wns timing__hold__wns ir__drop__worst").split(): print(k, g(k))
print("== TIMING corner: setup_ws setup_r2r hold_ws slew_vio")
for c in ("nom_tt_025C_1v80", "max_ss_100C_1v60", "min_ff_n40C_1v95"):
    print(c, *(g(f"{k}__corner:{c}") for k in ("timing__setup__ws", "timing__setup_r2r__ws", "timing__hold__ws", "design__max_slew_violation__count")))
nl = open(glob.glob(R + "/final/nl/*.nl.v")[0]).read()
c = collections.Counter(re.findall(r"^\s*sky130_fd_sc_hd__(\w+?)(?:_\d+)? \S+ \(", nl, re.M))
kind = lambda n: "flip-flop" if n.startswith("df") else "clock" if n.startswith("clk") else "delay/hold" if n.startswith("dly") else \
    "buffer/inverter" if n in ("buf", "inv", "bufinv", "bufbuf") else "fill/tap/decap" if re.match("fill|tap|decap|conb|diode", n) else "logika"
k = collections.Counter()
for n, v in c.items(): k[kind(n)] += v
print("== SEL", dict(k)); print(c.most_common(16))
for corner in ("nom_tt_025C_1v80", "max_ss_100C_1v60"):
    f = glob.glob(R + f"/*-openroad-stapostpnr/{corner}/max.rpt")
    if f:
        t = open(f[0]).read(); i = t.find("Startpoint"); print(f"== JALUR KRITIS {corner}"); print(t[i:t.find("slack", i) + 30][:4200])
