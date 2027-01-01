"""Menggambar diagram rancangan untuk laporan."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, Ellipse
plt.rcParams.update({"font.size":8,"font.family":"Arial"})
BL,GR,OR,GY="#dbe8f6","#dff0e0","#fbe7cf","#eeeeee"
def new(w,h):
    f=plt.figure(figsize=(w,h)); a=f.add_axes([0,0,1,1]); a.set_xlim(0,w*10); a.set_ylim(0,h*10); a.axis("off"); return f,a
def box(a,x,y,w,h,t,c=BL,fs=8,b=False): 
    a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0,rounding_size=.7",fc=c,ec="#333",lw=.9)); a.text(x+w/2,y+h/2,t,ha="center",va="center",fontsize=fs,fontweight="bold" if b else None)
def arr(a,pts,t="",tx=None,fs=7,style="-|>",ls="-",ha="center"):
    xs,ys=zip(*pts)
    if len(pts)>2: a.plot(xs[:-1],ys[:-1],color="#333",lw=.9,ls=ls,solid_capstyle="butt")
    a.annotate("",xy=pts[-1],xytext=pts[-2],arrowprops=dict(arrowstyle=style,color="#333",lw=.9,ls=ls,shrinkA=0,shrinkB=0,mutation_scale=8))
    if t:
        x,y=tx or ((xs[0]+xs[1])/2,(ys[0]+ys[1])/2+1); a.text(x,y,t,fontsize=fs,ha=ha,va="center",fontfamily="Consolas")
def save(f,n): f.savefig(f"gambar/{n}.png",dpi=200); plt.close(f)

# 1 blackbox
f,a=new(6.4,3.0); box(a,22,3,20,24,"",BL); a.text(32,16,"reaction_core",ha="center",fontsize=10,fontweight="bold"); a.text(32,13,"CLKS_PER_MS = 50000\nLOCK_MS = 10",ha="center",va="top",fontsize=7,fontfamily="Consolas")
for y,n,d in [(23.5,"clk","clock 50 MHz"),(18,"rst_n","reset, aktif rendah"),(12.5,"btn_start","tombol START"),(7,"btn_react","tombol REACT")]:
    arr(a,[(13,y),(22,y)]); a.text(12.4,y+.9,n,ha="right",va="center",fontfamily="Consolas",fontsize=8.5); a.text(12.4,y-1.2,d,ha="right",va="center",fontsize=6.8,color="#555")
for y,n,d in [(24.5,"led_go","indikator GO"),(19.7,"led_foul","indikator curang"),(14.9,"seg_hundreds[6:0]","digit ratusan"),(10.1,"seg_tens[6:0]","digit puluhan"),(5.3,"seg_ones[6:0]","digit satuan")]:
    arr(a,[(42,y),(50,y)]); a.text(50.6,y+.9,n,va="center",fontfamily="Consolas",fontsize=7.8); a.text(50.6,y-1.2,d,va="center",fontsize=6.8,color="#555")
save(f,"d01-blackbox")

# 2 datapath
f,a=new(6.8,5.6)
def zona(x,y,w,h,t): a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0,rounding_size=1",fc="#fafafa",ec="#888",ls="--",lw=.9)); a.text(x+1,y+h-1.5,t,fontsize=7.5,color="#555",va="center")
mono=dict(fontfamily="Consolas",fontsize=7,va="center")
zona(11,1.5,56,34.5,"DATAPATH"); zona(11,39.5,46,15,"CONTROL PATH")
box(a,31,43,23,7.5,"FSM reaction_core\n5 state",OR,8.5,True)
box(a,14.5,47.6,10,3.4,"btn_cond START",GR,6.3); box(a,14.5,42.2,10,3.4,"btn_cond REACT",GR,6.3)
for y,n,p_ in [(49.3,"btn_start","start_p"),(43.9,"btn_react","react_p")]:
    arr(a,[(9.5,y),(14.5,y)]); a.text(9.1,y,n,ha="right",**mono); arr(a,[(24.5,y),(31,y)],p_,(27.7,y+1))
box(a,13,20,11,6,"tick_gen\npulsa 1 ms"); box(a,13,5,11,6,"lfsr16\nacak 11 bit"); box(a,29,5,12,6,"delay_ms\nhitung mundur\n12 bit"); box(a,29,20,12,6,"bcd_counter3\n000 - 999")
box(a,45,20,8,6,"mux kode\n12 bit"); box(a,57,20,8,6,"seg7 (3x)"); box(a,57,5,8,6,"register\nkeluaran\n23 bit")
# tick: ke kedua btn_cond, FSM, dan delay_ms
a.plot([18.5,18.5],[26,37.8],color="#333",lw=.9); a.text(18,31,"tick",ha="right",**mono)
arr(a,[(18.5,37.8),(18.5,42.2)]); arr(a,[(18.5,37.8),(12.6,37.8),(12.6,48.4),(14.5,48.4)]); arr(a,[(18.5,37.8),(32.5,37.8),(32.5,43)])
arr(a,[(24,22),(26.3,22),(26.3,9.5),(29,9.5)]); a.text(26.7,15,"tick",ha="left",**mono)
arr(a,[(24,6.8),(29,6.8)],"rnd",(26.4,7.8))
# perintah dan laporan FSM
arr(a,[(35,43),(35,26)]); a.text(34.6,33,"count_en",ha="right",**mono)
arr(a,[(38.5,26),(38.5,43)]); a.text(38.9,33,"at_max",ha="left",**mono)
arr(a,[(41,8),(43.3,8),(43.3,43)]); a.text(42.9,15,"delay_ms",ha="right",**mono); a.text(42.9,13.4,"= 0",ha="right",**mono)
arr(a,[(49,43),(49,26)]); a.text(49.4,33,"state",ha="left",**mono)
arr(a,[(41,23),(45,23)]); arr(a,[(53,23),(57,23)],"kode",(55,24.1)); arr(a,[(61,20),(61,11)],"seg",(61.5,15.5),ha="left")
arr(a,[(54,47),(66.3,47),(66.3,8),(65,8)]); a.text(60.5,48,"state",ha="center",**mono)
arr(a,[(61,5),(61,.2)]); a.text(60.4,.6,"led_go, led_foul, seg_*",ha="right",**mono)
# begin_*: lencana di blok asal dan tujuan supaya garis tidak bertumpuk
def lencana(x,y,t,c): a.text(x,y,t,ha="center",va="center",fontsize=6.3,fontfamily="Consolas",color="white",bbox=dict(boxstyle="round,pad=.25",fc=c,ec="none"))
W,Gc="#a8521b","#2f6b3a"
lencana(50,52.2,"begin_wait",W); lencana(40.5,52.2,"begin_go",Gc)
lencana(15.9,18.5,"begin_wait",W); lencana(21.6,18.5,"begin_go",Gc); lencana(35,3.6,"begin_wait",W); lencana(35,18.5,"begin_go",Gc)
save(f,"d02-datapath")

# 3 FSM
f,a=new(6.4,3.6)
P={"S_IDLE":(9,27),"S_WAIT":(31,27),"S_GO":(54,27),"S_RESULT":(54,8),"S_FOUL":(20,8)}; O={"S_IDLE":"tampil ---","S_WAIT":"tampilan padam","S_GO":"led_go = 1","S_RESULT":"tampil waktu","S_FOUL":"led_foul = 1, Err"}
for n,(x,y) in P.items(): a.add_patch(Ellipse((x,y),15,8,fc=OR if n!="S_IDLE" else GR,ec="#333",lw=1)); a.text(x,y+1,n,ha="center",va="center",fontweight="bold",fontsize=8.5); a.text(x,y-1.5,O[n],ha="center",va="center",fontsize=6.6)
arr(a,[(9,35.4),(9,31)]); a.text(10,34.3,"rst_n = 0",fontfamily="Consolas",fontsize=7,va="center")
arr(a,[(16.5,27),(23.5,27)],"start_p",(20,28.2)); arr(a,[(38.5,27),(46.5,27)],"delay_ms=0",(42.5,28.2)); arr(a,[(54,23),(54,12)],"react_p",(54.7,18.6),ha="left"); a.text(54.7,16.8,"atau at_max",fontsize=7,va="center",fontfamily="Consolas")
arr(a,[(49,11),(35,23.4)],"start_p",(43.5,18.5),ha="left"); arr(a,[(26.5,23.7),(18.2,11.9)],"react_p",(21.2,19),ha="right"); arr(a,[(24.5,11.3),(31,23)],"start_p",(29.3,17),ha="left")
save(f,"d03-fsm")

# 4 hierarki
f,a=new(6.4,2.7)
box(a,2,20,18,5,"basys3_top\n(wrapper Vivado)",GY); box(a,23,20,18,5,"top\n(wrapper DESim)",GY); box(a,44,20,18,5,"tb_reaction_core\n(testbench)",GY)
box(a,20,11,24,5,"reaction_core  (core portabel)",OR,8.5,True)
for x in (11,32,53): arr(a,[(x,20),(32,16)])
for i,(n) in enumerate(["tick_gen","btn_cond x2","lfsr16","bcd_counter3","seg7 x3"]): x=1.5+i*12.5; box(a,x,2,11,4.5,n,BL,7.5); arr(a,[(32,11),(x+5.5,6.5)])
save(f,"d04-hierarki")

# 5 alur RTL-to-GDSII
f,a=new(6.4,2.6)
S=["RTL\nSystemVerilog","Sintesis\nYosys","Floorplan\nOpenROAD","Penempatan\nOpenROAD","Pohon clock\nTritonCTS","Routing\nTritonRoute","Signoff\nMagic, KLayout,\nNetgen, OpenSTA","GDSII"]
for i,s in enumerate(S):
    r,c=divmod(i,4); x=1.5+c*15.9; y=15.5 if r==0 else 3; box(a,x,y,13,7,s,[GR,BL,BL,BL,BL,BL,OR,GR][i],7.6)
    if c<3: arr(a,[(x+13,y+3.5),(x+15.9,y+3.5)])
arr(a,[(55.7,15.5),(55.7,12.7),(8,12.7),(8,10)]); save(f,"d05-alur")

# 6 flowchart
f,a=new(6.2,7.2)
def dia(x,y,w,h,t): a.add_patch(Polygon([(x-w/2,y),(x,y+h/2),(x+w/2,y),(x,y-h/2)],fc=OR,ec="#333",lw=.9)); a.text(x,y,t,ha="center",va="center",fontsize=7.5)
box(a,21,67,16,3.6,"Reset, tampil ---",GR)
dia(29,59,20,8,"START ditekan?"); box(a,17,46.5,24,5,"delay_ms = 2000 + rnd\ntampilan padam"); dia(29,38,20,8,"REACT ditekan?"); dia(29,26.5,20,8,"delay_ms = 0?"); box(a,17,14.5,24,5,"BCD = 000, led_go = 1"); dia(29,6,24,8,"REACT ditekan\natau 999 ms?")
box(a,46,35.5,14,5,"led_foul = 1\ntampil Err",GY); box(a,46,3.5,14,5,"tampil waktu\nled_go = 0",GR)
arr(a,[(29,67),(29,63)]); arr(a,[(29,55),(29,51.5)],"ya",(30.5,53.4)); arr(a,[(29,46.5),(29,42)]); arr(a,[(29,34),(29,30.5)],"tidak",(31.3,32.3)); arr(a,[(29,22.5),(29,19.5)],"ya",(30.5,21.2)); arr(a,[(29,14.5),(29,10)])
arr(a,[(39,38),(46,38)],"ya",(42.3,39)); arr(a,[(41,6),(46,6)],"ya",(43.3,7))
arr(a,[(19,59),(12,59),(12,64.8),(29,64.8)],"tidak",(15.5,60)); arr(a,[(19,26.5),(10,26.5),(10,44),(29,44)],"tidak, tiap tick delay_ms - 1",(1,24.5),ha="left"); arr(a,[(17,6),(10,6),(10,12.3),(29,12.3)],"tidak, tiap tick BCD + 1",(1,4.5),ha="left")
arr(a,[(53,40.5),(53,59),(39,59)]); a.plot([60,61.2,61.2,53],[6,6,57,57],color="#333",lw=.9); a.text(46,60.2,"tunggu START",fontsize=7,ha="center",fontfamily="Consolas")
save(f,"d06-flowchart")

# 7 garis waktu
f,a=new(6.4,1.9)
xs=[4,10,36,50,60]; a.plot([2,62],[9,9],color="#333",lw=1.2)
for x,t,s in zip(xs[1:4],["0 ms","2960 ms","3175 ms"],["START ditekan","jeda habis,\nLED GO menyala","REACT ditekan"]): a.plot([x,x],[7.6,10.4],color="#333",lw=1); a.text(x,6.4,t,ha="center",va="center",fontsize=8); a.text(x,3.6,s,ha="center",va="center",fontsize=7)
for x0,x1,t,c in [(2,10,"IDLE",GY),(10,36,"WAIT (jeda acak 2000 + 960)",BL),(36,50,"GO, 215 ms",GR),(50,62,"RESULT, 215",OR)]: box(a,x0,11.2,x1-x0,4.6,t,c,7.5)
save(f,"d07-contoh")
