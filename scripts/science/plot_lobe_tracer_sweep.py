"""Figures for the tracer sweep. Uses the compact native tables only."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, NullLocator
import numpy as np

from summarise_lobe_tracer_sweep import CASES, METRICS, PRIMARY, PRODUCTS, SIDES, SWEEP


INK = "#142f43"
TEAL = "#007962"
GOLD = "#bb570c"
BLUE = "#2865b2"
LILAC = "#80498a"
GREY = "#536978"
COLORS = [BLUE, GOLD, TEAL, LILAC]
AGE_COLORS = ["#254c85", "#178573", "#b88410", "#b04b28", "#764696"]
LABELS = ["Cluster · high", "Cluster · low", "Group · high", "Group · low"]


def setup(ax, log=False):
    ax.spines[["top","right","left"]].set_visible(False)
    ax.spines["bottom"].set_color("#c0cbd1")
    ax.tick_params(length=0, pad=5, colors=GREY)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#e6ebef", lw=.75)
    if log:
        ax.set_xscale("log")
        ax.set_xlim(8e-7, .125)
        ax.xaxis.set_minor_locator(NullLocator())
        ax.set_xticks(SWEEP[::2], ["10⁻⁶","10⁻⁵","10⁻⁴","10⁻³","10⁻²","10⁻¹"])
        ax.axvline(PRIMARY, color="#8697a3", lw=1, ls=":", zorder=1)


def read(path):
    with path.open() as handle:
        return list(csv.DictReader(handle))


def curves(folder):
    rows = read(folder / "curves.csv")
    fig, axs = plt.subplots(4,5, figsize=(15.6,10.2), sharex=True)
    titles = ["Volume", "Enthalpy (2.5pV)", "Area at 0°", "Area at 45°", "Area at 90°"]
    for i, case in enumerate(CASES):
        for n, (ax, key) in enumerate(zip(axs[i], METRICS, strict=True)):
            setup(ax, True)
            ax.set(ylim=(0,1.62) if n<2 else (.5,1.31),
                   yticks=[0,.5,1,1.5] if n<2 else [.5,.75,1,1.25])
            ax.axhline(1,lw=.8,color="#93a4ae")
            if i == 0:
                ax.set_title(titles[n],fontsize=12,loc="left",pad=11,weight="bold",color=INK)
            if n == 0:
                ax.set_ylabel(case, color=INK, fontsize=12, weight="bold",labelpad=10)
            ax.tick_params(labelsize=9)
            for col, age in zip(AGE_COLORS, range(10,51,10), strict=True):
                if case == "G-HI" and age == 50:
                    continue
                for side, style in zip(SIDES, ("--","-"), strict=True):
                    sample = [r for r in rows if r["case"]==case and int(r["snapshot_index"])==age
                              and r["hemisphere"]==side]
                    if [float(r["cut"]) for r in sample] != list(SWEEP):
                        raise ValueError("Incomplete side")
                    y = np.array([float(r[key]) for r in sample])
                    ax.plot(SWEEP,y/y[SWEEP.index(PRIMARY)],color=col,ls=style,lw=1.25,alpha=.86)
    fig.subplots_adjust(left=.066, right=.987,bottom=.125,top=.837,wspace=.23,hspace=.22)
    fig.text(.05,.944,"Lobe size and enthalpy depend on the tracer cut",color=INK,fontsize=21,weight="bold")
    fig.text(.05,.903,"Each curve is relative to the same lobe at 0.001 (vertical dotted line)."
             "   The area panels use a narrower vertical scale.",fontsize=12,color=GREY)
    fig.text(.52,.066,"Minimum jet tracer fraction",ha="center",color=INK,fontsize=11)
    handles = [Line2D([],[],color=c,lw=2,label=f"{a} Myr") for c,a in zip(AGE_COLORS,range(10,51,10))]
    handles += [Line2D([],[],color=INK,lw=1.6,ls=s,label=t) for s,t in (("--","−z"),("-","+z"))]
    fig.legend(handles=handles,ncol=7,loc="lower center",frameon=False,bbox_to_anchor=(.51,.004))
    fig.savefig(folder/"native_curves.png",dpi=165)
    plt.close(fig)


def energetics(folder):
    table = read(folder / "bipolar.csv")
    y = {(r["case"],int(r["snapshot_index"]),float(r["cut"])):float(r["enthalpy_over_delivery"])
         for r in table}
    fig, (left,right) = plt.subplots(1,2, figsize=(12.7,5.7), sharey=True)
    fig.subplots_adjust(left=.081,right=.937,top=.738,bottom=.208,wspace=.15)
    fig.text(.049,.905,"How much of the delivered energy does 2.5pV recover?",color=INK,weight="bold",fontsize=19)
    fig.text(.05,.847,"Both lobes combined. Each estimate uses the same measured energy delivery for that case and age.",
             fontsize=11.3,color=GREY)
    for ax, txt in ((left,"Four runs at 30 Myr"),(right,"Low-power cluster over time")):
        setup(ax, ax is left)
        ax.set_title(txt,loc="left",weight="bold",color=INK,fontsize=13,pad=13)
        ax.axhline(1,lw=1.3,ls=(0,(4,3)),color="#73828c")
        ax.set(ylim=(0,1.24),yticks=np.arange(0,1.21,.2))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v,p: f"{100*v:.0f}%"))
    left.set_xlabel("Minimum jet tracer fraction",labelpad=10,color=INK)
    left.set_ylabel("Lobe enthalpy / delivered energy",labelpad=10,color=INK)
    for case,c in zip(CASES,COLORS,strict=True):
        left.plot(SWEEP,[y[case,30,t] for t in SWEEP],lw=2,ms=4,marker="o",color=c,label=case)
    left.legend(ncol=4,loc="upper left",bbox_to_anchor=(0,-.22),frameon=False,fontsize=10,
                handlelength=1.6,borderaxespad=0,columnspacing=1.2)
    ages = list(range(10,51,10))
    right.set(xlim=(8.8,53),xticks=ages)
    right.set_xlabel("Source age (Myr)",labelpad=10,color=INK)
    for t,c,symbol in ((1e-4,TEAL,"s"),(1e-3,INK,"o"),(1e-2,GOLD,"^")):
        h = [y["C-LO",a,t] for a in ages]
        right.plot(ages,h,lw=2.3,marker=symbol,ms=5.5,color=c,label=f"{t:g}")
        right.text(51.5,h[-1],f"{100*h[-1]:.1f}%",ha="left",va="center",color=c,fontsize=11,
                   weight="bold",clip_on=False,bbox=dict(fc="white",ec="none",pad=.8))
    right.legend(ncol=3,loc="upper left",bbox_to_anchor=(.045,-.22),frameon=False,fontsize=10,
                 handlelength=1.6,borderaxespad=0,columnspacing=1.7)
    fig.savefig(folder/"enthalpy_by_cut.png",dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, default=PRODUCTS)
    args = parser.parse_args()
    curves(args.folder)
    energetics(args.folder)
