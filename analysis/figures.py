"""Draw the blog figures from local tables and the unchanged example renders."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "results" / "examples"
INK, SLATE, FAINT = "#13283A", "#456073", "#D8E1E5"
BLUE, GREEN, ORANGE, PLUM = "#1557A0", "#007F76", "#BC4A20", "#804B94"
METHODS = {
    "sparse": ("SAE Top 3", BLUE, "o"),
    "e-interp": ("BioCLIP", ORANGE, "s"),
    "tok-interp": ("Token", PLUM, "^"),
    "top32": ("SAE Top 32", GREEN, "D"),
}
PAIRS = {
    "150940-165474": "S. cerulea → S. discolor",
    "16462-70542": "M. alba → M. flava",
    "70542-16462": "M. flava → M. alba",
}


def read(file):
    with file.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def save(fig, folder, name, *, vector=False):
    fig.savefig(folder / (name + ".png"), dpi=300 if vector else 178, facecolor="white")
    if vector:
        fig.savefig(folder / (name + ".pdf"), facecolor="white",
                    metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def photo(fig, name, x, y, w):
    """Place a full square frame, preserving its original aspect ratio."""
    ax = fig.add_axes([x, y, w, w * fig.get_figwidth() / fig.get_figheight()])
    ax.imshow(plt.imread(EXAMPLES / (name + ".png")))
    ax.set_axis_off()


def grid(folder, name, rows, headings, labels=None, second=None):
    n = len(headings)
    left, gap, top = (1.53 if labels else 0.02), 0.065, 0.40
    w = 10
    side = (w - left - gap * (n - 1) - 0.02) / n
    col_gap = gap
    if second:
        gap = .44
    h = len(rows) * (side + gap) - gap + top + 0.02
    fig = plt.figure(figsize=(w, h))
    for i, names in enumerate(rows):
        y = (h - top - side - i * (side + gap)) / h
        if labels:
            for j, text in enumerate(labels[i]):
                fig.text(0.008, y + (side/2 + 0.14 - j*0.26)/h, text, va="center",
                         fontsize=13 if j == 0 else 11, weight="bold" if j == 0 else "normal",
                         color=INK if j == 0 else SLATE)
        for col, item in enumerate(names):
            x = (left + col * (side + col_gap)) / w
            if not i or second:
                names_above = headings if i == 0 else second
                fig.text(x + side / (2*w), y + (side+.20)/h, names_above[col], ha="center",
                         va="center", size=13, weight="bold", color=BLUE if col == 1 else INK)
            photo(fig, item, x, y, side/w)
    save(fig, folder, name)


def plates(folder):
    grid(folder, "butterfly_steering", [["wings-862012-" + a for a in ("base", "f15574", "bio100")]],
         ["Source butterfly", "One feature changed", "Donor moth"])
    rows = [[f"screen-{s}-{tag}" for tag in (f+"_off", "base", f+"_up")]
            for s, f in ((812401, "f15574"), (812402, "f7016"), (812401, "f2978"))]
    grid(folder, "feature_discovery", rows, ["Set to zero", "Unedited", "Set to maximum"],
         [("f15574","812401"), ("f7016","812402"), ("f2978","812401")])
    grid(folder, "two_feature_control", [
        ["dorsal-710028-" + a for a in group]
        for group in [("base", "eye_m", "eye_2m"), ("blue", "both_m", "both_2m")]],
        ["f2978 = 0", "f2978 = 7.92", "f2978 = 15.84"],
        [("f7016","2.22  /  native"), ("f7016","0  /  removed")])
    grid(folder, "warblers", [
        [f"bird-{s}-{a}" for a in ("A","top3","embed","route")] for s in (920007,920018)],
        ["Source", "SAE Top 3", "BioCLIP 20%", "Routing"],
        [("920007","Warbler"), ("920018","Warbler")])
    grid(folder, "all_methods", [
        ["wings-862012-" + a for a in ("base", "f15574","f15574_150","bio100")],
        ["wings-862012-" + a for a in ("mixed","bio50","top50","drop50")]],
        ["Source", "15574 at 100%", "15574 at 150%", "Donor"],
        second=["Name mix","BioCLIP 50%","Top 32 at 50%","Omit 15574"])


def pipeline(folder):
    fig = plt.figure(figsize=(10, 2.7))
    ax = fig.add_axes([0,0,1,1], xlim=(0,10), ylim=(0,2.7))
    ax.set_axis_off()
    for x, title, subtitle in [(1.04, "Taxonomy", "J. oenone"), (3.59, "BioCLIP-2", "768 values"),
                               (6.29, "SAE code", "16,384 weights"), (8.99, "Generator", "TaxaAdapter")]:
        ax.text(x,2.5,title,weight="bold",ha="center",size=14,color=INK)
        ax.text(x,2.13,subtitle,ha="center",size=12.5,color=SLATE)
    for y, label, x in [(1.68,"Insecta",.15),(1.28,"Lepidoptera",.33),(.88,"Nymphalidae",.51),(.48,"Junonia",.69)]:
        ax.text(x,y,label,fontsize=11.8,ha="left",va="center",color=SLATE)
        ax.plot([x-.12,x-.04],[y,y],color=GREEN,lw=2.2)
    for x in (2.06, 4.68, 7.40):
        ax.annotate("", (x+.43,1.17),(x,1.17),arrowprops={"arrowstyle":"->","color":SLATE,"lw":1.6})
    heights = np.array([.35,.57,.45,.79,.2,.53,.74,.13,.4,.32,.55,.65,.3,.75,.53,.26,.42])
    ax.bar(2.72 + np.arange(len(heights))*.107, heights*1.55, width=.075, bottom=.55, color=GREEN)
    x0=5.41+np.arange(23)*.08
    ax.bar(x0, .035, width=.058, bottom=.55, color=SLATE)
    ax.bar(x0[[2,7,13,20]], [.36,.62,.20,.42], width=.06,bottom=.55,color=BLUE)
    ax.bar(x0[13], 1.0, bottom=.75, width=.06,color=ORANGE)
    ax.text(6.58,1.72,"edit",color=ORANGE,fontsize=12,weight="bold")
    photo(fig, "wings-862012-f15574", .825, .144, .156)
    ax.text(5.4,.10,"Schematic values    /    Edit → decode the change → add it to the original vector",
            ha="center", va="bottom", fontsize=11, color=SLATE)
    save(fig,folder,"how_it_works",vector=True)


def seed_matrix(tables, folder):
    rows = [r for r in read(tables / "butterfly_pairs.csv") if r["arm"] == "f15574"]
    rows.sort(key=lambda r: int(r["seed"]))
    fig=plt.figure(figsize=(10,3.35))
    photo(fig,"wings-862001-base",.001,.24,.205)
    photo(fig,"wings-862001-f15574",.213,.24,.205)
    for x, label in [(.103,"Original"),(.315,"Edited")]:
        fig.text(x,.91,label,ha="center",weight="bold",size=13,color=INK)
    fig.text(.21,.11,"862001   /   Donor rank   3,657 → 79",ha="center",size=11.6,color=SLATE)
    ax=fig.add_axes([.439,.02,.56,.95], xlim=(-7.85,18.6),ylim=(-1.28,5.55))
    ax.set_axis_off()
    for j,r in enumerate(rows):
        ax.text(j+.38,4.98,r["seed"][-2:],ha="center",va="center",fontsize=8.8,color=SLATE)
    for i,(key,label,c) in enumerate([("b_rising","B score ↑",BLUE),("band_hit","New band",GREEN),
                                      ("cooccurrence","Also blue",GREEN),("joint_hit","Kept blue",GREEN)]):
        y=4.14-i*1.25
        ax.text(-.35,y,label,ha="right",va="center",weight="bold",size=11,color=INK)
        for j,r in enumerate(rows):
            yes = int(r[key])
            ax.add_patch(Rectangle((j,y-.26),.80,.52,facecolor=c if yes else "#E5EAEC"))
        ax.text(16.45,y,str(sum(int(r[key]) for r in rows)),ha="left",va="center",
                fontsize=12,weight="bold",color=INK)
    ax.text(-7.64,-.67,"Each column follows one seed. Gray = unconfirmed.",fontsize=10.8,color=SLATE)
    save(fig, folder, "seed_check",vector=True)


def tradeoff(tables, folder):
    curves = read(tables / "bird_curves.csv")
    frozen = {(r["pair"],r["method"]):r for r in read(tables / "bird_directions.csv")
              if r["analysis"]=="frozen"}
    fig,axes=plt.subplots(1,3,figsize=(10,3.96),sharey=True)
    fig.subplots_adjust(left=.085,right=.983,bottom=.228,top=.737,wspace=.16)
    for ax,(key,title) in zip(axes, PAIRS.items()):
        ax.set_title(title, fontstyle="italic",fontsize=12.3,pad=9)
        ax.set(xlim=(-.025,1.025),ylim=(-.035,1.045))
        ax.set_xticks([0,.25,.50,.75,1],["0","25","50","75","100"])
        ax.set_yticks([0,.25,.50,.75,1],["0","25","50","75","100"])
        ax.grid(axis="y", color=FAINT,lw=.7)
        ax.axvline(.5, ls=(0,(3,3)),lw=1.1,color=SLATE)
        for m,(_,c,mark) in reversed(list(METHODS.items())):
            r=sorted((s for s in curves if s["method"]==m and s["pair"]==key),key=lambda x:float(x["dose"]))
            ax.plot([float(s["acq"]) for s in r],[float(s["ret"]) for s in r],
                    lw=2.0 if m=="sparse" else 1.4,c=c,marker=mark,ms=3.3,alpha=.92)
            f=frozen[key,m]
            ax.plot(float(f["acq"]),float(f["ret"]),marker=mark, ms=8, mew=1.35, mec="white",color=c,zorder=8)
        ax.tick_params(labelsize=10)
    axes[0].set_ylabel("Source retained (%)",size=12)
    fig.text(.53,.055,"Target acquired (%)",ha="center",size=12)
    handles=[Line2D([],[],lw=2,color=c,marker=m,label=label) for label,c,m in METHODS.values()]
    fig.legend(handles=handles,loc="upper center",ncol=4,fontsize=12.1,frameon=False,bbox_to_anchor=(.53,1.02))
    save(fig, folder,"acquisition_retention",vector=True)


def retention(tables,folder):
    summary={(r["analysis"],r["method"]):r for r in read(tables/"bird_summary.csv")}
    fig,axs=plt.subplots(1,2,figsize=(10,3.12),sharey=True)
    fig.subplots_adjust(left=.137,right=.97,bottom=.24,top=.78,wspace=.22)
    for ax,mode,title in zip(axs,("frozen","resolved"),("Development settings","Rematched on the test set")):
        ax.set_title(title,pad=10,fontsize=12.6,weight="bold")
        ax.set(xlim=(-10,34),ylim=(-.6,2.6))
        ax.axvline(0,lw=1.3,color=INK)
        ax.set_xticks([-10,0,10,20,30])
        ax.set_yticks([2,1,0],["BioCLIP","Token","SAE Top 32"])
        ax.tick_params(labelsize=10.6)
        for i,method in enumerate(("e-interp","tok-interp","top32")):
            r=summary[mode,method]
            lo,x,hi=[100*float(r[k]) for k in ("lo_ret","delta_ret","hi_ret")]
            y=2-i
            ax.hlines(y,lo,hi,linewidth=2.35,color=BLUE)
            ax.scatter(x,y,s=48,facecolor=BLUE,edgecolor="white",zorder=5)
            ax.text(x,y+.17,f"{x:+.1f}",color=BLUE,ha="center",size=11.5,weight="bold")
    fig.text(.535,.038,"Retention difference in percentage points   /   SAE Top 3 minus comparator",
             ha="center",size=11.8,color=SLATE)
    save(fig,folder,"heldout_comparison",vector=True)


def run(tables, folder):
    folder.mkdir(exist_ok=True, parents=True)
    with plt.rc_context({"font.family":"DejaVu Sans","pdf.fonttype":42,"svg.fonttype":"none",
                         "axes.spines.top":False, "axes.spines.right":False, "axes.edgecolor":FAINT,
                         "axes.labelcolor":INK,"xtick.color":SLATE,"ytick.color":SLATE,
                         "text.color":INK,"axes.titlecolor":INK}):
        plates(folder)
        pipeline(folder)
        seed_matrix(tables,folder)
        tradeoff(tables,folder)
        retention(tables,folder)
