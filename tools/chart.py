import sys, os, datetime as dt
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Rectangle
lang=sys.argv[1]
dark=len(sys.argv)>2 and sys.argv[2]=="d"
antique=len(sys.argv)>2 and sys.argv[2]=="a"
if lang=="ko":
    fp=next((f for f in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc","/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc"] if os.path.exists(f)), None)
    if fp: fm.fontManager.addfont(fp)
    if fp: plt.rcParams["font.family"]=fm.FontProperties(fname=fp).get_name()
rows=[list(map(float,r.split(","))) for r in open(sys.argv[3] if len(sys.argv)>3 else "btc5m.csv").read().strip().split(";")]
KST=dt.timedelta(hours=9)
t0=rows[0][0]
fig,ax=plt.subplots(figsize=(6.4,4.2),dpi=220)
if dark:
    fig.patch.set_facecolor("#162641"); ax.set_facecolor("#162641")
if antique:
    fig.patch.set_facecolor("#F4ECD8"); ax.set_facecolor("#F4ECD8")
for i,(t,o,h,l,c) in enumerate(rows):
    col=("#9E2B25" if c>=o else "#2F4A6D") if antique else ("#16A34A" if c>=o else "#DC2626")
    ax.vlines(i,l,h,color=col,lw=0.6)
    ax.add_patch(Rectangle((i-0.35,min(o,c)),0.7,max(abs(c-o),3),color=col,lw=0))
n=len(rows)
import json
cfg=json.load(open(sys.argv[4])) if len(sys.argv)>4 else None
zones=[(46045.3,47041.7,"#2563EB",0.08,"4H LS"),(47844.5,48750,"#DC2626",0.08,"4H LS"),(46529.1,46812.3,"#2563EB",0.15,"1H LS"),(47671.5,48064.7,"#DC2626",0.15,"1H LS")]
if cfg: zones=[tuple(z) for z in cfg["zones"]]
if antique: zones=[(z[0],z[1],"#2F4A6D" if z[2]=="#2563EB" else "#9E2B25",z[3]*0.9,z[4]) for z in zones]
for lo,hi,c,a,lab in zones:
    ax.add_patch(Rectangle((0,lo),n+12,hi-lo,color=c,alpha=a,lw=0))
    ax.text(n+11,hi-40,lab,ha="right",va="top",fontsize=6,color=c)
idx={int(r[0]):i for i,r in enumerate(rows)}
sigs=[(1796697600,"SELL","A"),(1796707800,"SELL","A"),(1796711400,"BUY","A"),(1796666700,"BUY","B"),(1796713500,"BUY","B")]
if cfg: sigs=[tuple(x) for x in cfg["sigs"]]
# Labels sit in lanes above (SELL) and below (BUY) the candles so they never overlap.
lo_=min(r[3] for r in rows); hi_=max(r[2] for r in rows); rg_=hi_-lo_
LANE=rg_*0.062; GAP=n*0.088
lanes={"BUY":[],"SELL":[]}
for t,s,g in sorted(sigs):
    i=idx[t]; bar=rows[i]; used=lanes[s]
    k=next((j for j,x in enumerate(used) if i-x>=GAP),len(used))
    if k==len(used): used.append(i)
    else: used[k]=i
    if s=="BUY":
        col=("#9E2B25" if g=="A" else "#8A6A1F") if antique else ("#16A34A" if g=="A" else "#7C3AED")
        tip,y,va=bar[3],lo_-rg_*0.07-k*LANE,"top"; lab=f"{g} BUY" if lang=="en" else f"{g} 매수"; mk="^"; off=-rg_*0.018
    else:
        col="#2F4A6D" if antique else "#DC2626"
        tip,y,va=bar[2],hi_+rg_*0.07+k*LANE,"bottom"; lab=f"{g} SELL" if lang=="en" else f"{g} 매도"; mk="v"; off=rg_*0.018
    ax.plot([i,i],[tip+off,y],color=col,lw=0.7,ls=(0,(2,2)),zorder=2)
    ax.plot([i],[tip+off],marker=mk,color=col,ms=5,mew=0,zorder=4)
    ax.text(min(max(i,GAP*0.45),n+12-GAP*0.45),y,lab,ha="center",va=va,fontsize=7,color=col,weight="bold",zorder=5,bbox=dict(facecolor=fig.get_facecolor(),edgecolor="none",pad=0.8))
ticks=[i for i,r in enumerate(rows) if int(r[0]-t0)%(3*3600)==0]
ax.set_xticks(ticks); ax.set_xticklabels([(dt.datetime.utcfromtimestamp(rows[i][0])+KST).strftime("%H:%M") for i in ticks],fontsize=7)
ax.tick_params(axis="y",labelsize=7); ax.yaxis.tick_right()
ax.set_xlim(-2,n+12)
ax.set_ylim(*(cfg["ylim"] if cfg and cfg.get("ylim") else (lo_-rg_*0.09-max(1,len(lanes["BUY"]))*LANE, hi_+rg_*0.09+max(1,len(lanes["SELL"]))*LANE)))
for s in ["top","left"]: ax.spines[s].set_visible(False)
ax.spines["right"].set_color("#D1D5DB"); ax.spines["bottom"].set_color("#D1D5DB")
ax.grid(axis="y",color="#F3F4F6",lw=0.6)
ax.set_title("BTCUSDT.P · 5m · KST" if lang=="en" else "BTCUSDT.P · 5분봉 · 한국시간",fontsize=8,loc="left",color="#374151")
if antique:
    ax.tick_params(colors="#6B4F3A"); ax.title.set_color("#6B4F3A"); ax.grid(axis="y",color="#E6DCC3",lw=0.6)
    for sp in ["right","bottom"]: ax.spines[sp].set_color("#B9A47A")
if dark:
    for sp in ax.spines.values(): sp.set_color("#2B3B5C")
    ax.tick_params(colors="#AEBED2"); ax.title.set_color("#AEBED2"); ax.grid(axis="y",color="#1E2F50",lw=0.6)
plt.tight_layout(); import os
plt.savefig(os.path.join(cfg["out_dir"], f"chart_{lang}.png") if cfg and cfg.get("out_dir") else ((cfg["out"]+"_" if cfg else "")+f"chart_{lang}{'_dark' if dark else '_antique' if antique else ''}.png"),facecolor=fig.get_facecolor())
