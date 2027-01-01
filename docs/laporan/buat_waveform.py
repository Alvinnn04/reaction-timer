"""Menggambar waveform laporan dari rekaman simulasi (gambar/data-waveform.json)."""
import json, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 8, "font.family": "Arial"})
H = json.load(open("gambar/data-waveform.json"))
ST = ["IDLE", "WAIT", "GO", "RESULT", "FOUL"]
BUS = {"state", "delay_ms", "hundreds", "tens", "ones"}
def draw(ax, t0, t1, names, title, unit):
    for row, n in enumerate(names):
        y = len(names) - 1 - row; ev = H[n]
        for i, (a, v) in enumerate(ev):
            b = ev[i+1][0] if i+1 < len(ev) else 1e12
            if b <= t0 or a >= t1: continue
            last = b >= t1; a, b = max(a, t0), min(b, t1)
            if n in BUS:
                ax.plot([a,b,b,a,a],[y+.12,y+.12,y+.78,y+.78,y+.12],color="#1f5fa8",lw=.7)
                s = "x" if v is None else ST[v] if n=="state" else str(v)
                if (b-a) > (t1-t0)*.0165*len(s)+(t1-t0)*.004: ax.text((a+b)/2,y+.43,s,ha="center",va="center",fontsize=7)
            elif v is not None:
                h = y+.12+.66*v; ax.plot([a,b],[h,h],color="#1b7f3b",lw=1.1)
                if not last: ax.plot([b,b],[y+.12,y+.78],color="#1b7f3b",lw=.8)
    ax.set_yticks([len(names)-1-i+.43 for i in range(len(names))], names, fontfamily="Consolas", fontsize=7.5)
    ax.set_xlim(t0,t1); ax.set_ylim(-.05,len(names)); ax.set_title(title,fontsize=8.5,loc="left")
    ax.spines[["top","right","left"]].set_visible(False); ax.tick_params(axis="y",length=0)
    ax.ticklabel_format(axis="x",useOffset=False,style="plain"); ax.tick_params(axis="x",labelsize=7)
    if unit: ax.set_xlabel("siklus clock (10 siklus = 1 ms)",fontsize=7.5)
def fig(name, panels):
    hs=[len(p[2])*.23+.5 for p in panels]
    f,axs=plt.subplots(len(panels),1,figsize=(6.6,sum(hs)+.25),height_ratios=hs,squeeze=False)
    for i,(ax,p) in enumerate(zip(axs[:,0],panels)): draw(ax,p[0],p[1],p[2],p[3],i==len(panels)-1)
    f.tight_layout(h_pad=.9); f.savefig(f"gambar/{name}.png",dpi=200); plt.close(f)
B=["btn_start","btn_react"]; D=["hundreds","tens","ones"]
fig("w01-reset",[(0,45,["rst_n"]+B+["react_p","state","led_go","led_foul"],"Reset dilepas pada siklus 5; REACT saat IDLE diabaikan","")])
fig("w02-normal",[(0,34500,["rst_n"]+B+["state","delay_ms","led_go"]+D,"Putaran normal 215 ms, lalu REACT kedua saat RESULT diabaikan","")])
fig("w03-curang",[(33000,41000,B+["state","delay_ms","led_go","led_foul"],"REACT saat WAIT, lalu REACT kedua saat FOUL diabaikan",""),
  (62900,62930,["btn_react","react_p","state","delay_ms","led_go","led_foul"],"REACT tepat pada siklus terakhir WAIT",""),])
Z=["react_p","state"]+D
fig("w04-batas-bawah",[(103384,103398,Z,"batas_0ms: diterima pada siklus pertama GO",""),(124622,124640,Z,"batas_0ms_akhir: siklus terakhir sebelum 1 ms",""),(148256,148274,Z,"batas_1ms_awal: siklus pertama milidetik ke-1","")])
fig("w05-batas-tengah",[(185906,185930,Z,"batas_99ms_akhir",""),(214222,214246,Z,"batas_100ms_awal: pembawa dari 099 ke 100","")])
fig("w06-batas-atas",[(263114,263140,Z,"batas_998ms_akhir",""),(305890,305916,Z,"tepat_999ms",""),(339424,339450,Z,"batas_waktu_999ms: tanpa REACT, berhenti sendiri","")])
fig("w07-pantulan",[(340452,340490,["btn_start","start_p","state"],"START memantul 4 kali: hanya satu start_p",""),(369290,369335,["btn_react","react_p","state"]+D,"REACT memantul 5 kali: hanya satu react_p","")])
fig("w08-abaikan-start",[(369000,397500,B+["start_p","react_p","state","delay_ms","led_go"]+D,"START saat WAIT dan GO diabaikan, hasil 456 ms","")])
fig("w09-ditahan",[(397000,428000,B+["react_p","state","led_go"]+D,"REACT ditahan sejak sebelum START, hasil 780 ms","")])
fig("w10-lepas",[(428685,428770,B+["react_p","state","led_foul"],"REACT dilepas dan memantul saat WAIT: tidak dianggap curang",""),(496470,496560,B+["start_p","react_p","state"]+D,"START dilepas dan memantul saat RESULT: tidak memulai putaran baru","")])
fig("w11-reset-go",[(525700,526240,["rst_n","btn_start","state","led_go"]+D,"Reset ditekan 40 ms setelah GO","")])
fig("w12-acak",[(526000,563000,B+["state","delay_ms","led_go"]+D,"acak_00: jeda 3042 ms, hasil 516 ms",""),(1240900,1278700,B+["state","delay_ms","led_go"]+D,"acak_19: jeda 3449 ms, hasil 188 ms","")])
fig("w13-latensi",[(32366,32380,["btn_react","react_p","state","led_go"]+D,"Dari pin btn_react sampai FSM berpindah ke RESULT","")])
