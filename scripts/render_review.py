"""Render publication-quality derivatives from saved aggregates only."""
from __future__ import annotations

import argparse
import csv
import json
import tempfile
from pathlib import Path

from .reproduce import ROOT, external_path


def draw(out: Path, root: Path = ROOT) -> None:
    with tempfile.TemporaryDirectory(prefix="rt-plot-") as cfg:
        import os
        os.environ.setdefault("MPLCONFIGDIR", cfg)
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        matplotlib.rcParams.update({"svg.hashsalt":"rt-review-2026-12-04",
                                    "font.size":9,"axes.labelcolor":"#213a42","axes.spines.top":False,
                                    "axes.spines.right":False,"axes.spines.left":False})
        a = list(csv.DictReader((root / "phase3/results/task_contrast.csv").open(encoding="utf-8")))
        dmcc = json.loads((root / "phase3/results/dmcc.json").read_text(encoding="utf-8"))
        names={"hedge1":"Hedge 2018 S1","hedge2":"Hedge 2018 S2",
               "btsrw_standard":"Hedge 2019, 4-week","enkavi_holdout":"Enkavi holdout"}
        f,(p,q)=plt.subplots(2,1,figsize=(8.5,5.6),height_ratios=[3,1.35],layout="constrained",sharex=True)
        for y,r in enumerate(a):
            x,low,high=[float(r[k]) for k in ("interaction","low95","high95")]
            p.errorbar(x,y,xerr=[[x-low],[high-x]],fmt="o",capsize=4,lw=1.5,color="#08756c")
        p.set_yticks(range(len(a)),[f"{names[r['cohort']]} (n={r['n']})" for r in a])
        p.invert_yaxis()
        p.set_title("A  |  Same-person difference of gains: Flanker minus Stroop",loc="left",fontweight="bold")
        x=dmcc["delta"]
        low,high=dmcc["ci95"]
        q.errorbar(x,0,xerr=[[x-low],[high-x]],fmt="s",capsize=4,lw=1.5,color="#795688")
        q.set_yticks([0],[f"WashU DMCC (n={dmcc['matched_locked_n']})"])
        q.set_title("B  |  Independent Stroop only: trimmed minus arithmetic",loc="left",fontweight="bold")
        q.set_xlabel("Change in absolute-agreement ICC (nominal 95% participant-bootstrap intervals)")
        q.set_ylim(-.9,.9)
        for a0 in (p,q):
            a0.axvline(0,color="#626b70",ls="--",lw=1)
            a0.grid(axis="x",alpha=.12)
        q.set_xlim(-.15,.25)
        out.mkdir(parents=True,exist_ok=True)
        for ext,meta in (("png",{"Software":"matplotlib"}),("svg",{"Date":None}),
                         ("pdf",{"CreationDate":None,"ModDate":None})):
            f.savefig(out / f"task-transfer.{ext}",dpi=190,metadata=meta)
        plt.close(f)



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    output = external_path(args.out)
    if output.exists():
        parser.error("Choose a new external output directory")
    draw(output)


if __name__ == "__main__":
    main()
