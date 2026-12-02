"""Infographic + animation for pipeline-patrol-swarm, drawn from results/patrol.csv (mean of seeds)."""
import os, sys, csv, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from media_kit import *
FIG = os.path.join(HERE, "..", "figures"); RES = os.path.join(HERE, "..", "results")
rows = list(csv.DictReader(open(os.path.join(RES, "patrol.csv"))))
m = lambda lab, fp, col="mean_ttd": float(np.mean([float(r[col]) for r in rows if r["label"] == lab and r["fail_prob"] == fp]))


def info():
    infographic(os.path.join(FIG, "infographic.png"), kicker="pipeline-patrol-swarm  |  infrastructure protection",
        title="Five patrol robots, sixty pipeline sections, and someone tampering. How fast do you notice?",
        story="Think of night guards on a long fence. If each guard walks a fixed beat, a gap opens the moment one calls in sick. If they instead look at who has not been checked for longest and head there, the fence stays covered. "
              "This simulator tests that idea with drones and ground vehicles, with and without agent failures and radio loss.",
        steps=[("Build a pipeline network", "60 nodes joined by pipe segments, a depot, two fast drones with limited battery and three slow ground vehicles."),
               ("Choose where to go", "Gossip: each agent heads to the longest-unvisited section and shares what it has seen. Others: cyclic tour, fixed partition, random."),
               ("Tamper and measure", "40 tamper events appear at random times; record how long each takes to be found.")],
        stats=[(f"{m('gossip','0.0'):.0f} vs {m('partition','0.0'):.0f}", "mean ticks to detect tampering: gossip patrol vs fixed partition, all agents healthy"),
               (f"{m('gossip','0.6'):.0f} vs {m('random','0.6'):.0f}", "same comparison against random wandering when agents fail (60% failure chance)"),
               (f"{m('gossip-loss1.0','0.0'):.0f} vs {m('gossip','0.0'):.0f}", "gossip with the radio fully dead vs working: most of the benefit comes from each agent's own choice, not from chatter")],
        caveat="A synthetic graph with simple movement and failure models. One result is still unexplained: 95% message loss performs worse than 100% loss. Real pipelines have geometry, terrain, weather and communication limits not modelled here.",
        accent="amber", repo="github.com/olamida/pipeline-patrol-swarm")


def anim():
    pols = [("gossip", "Gossip patrol"), ("cyclic", "Cyclic tour"), ("random", "Random"), ("partition", "Fixed partition")]
    fig, _, _ = stage(10.4, 5.6, "How long until the tampering is found?", "Animated from results/patrol.csv: mean ticks to detect, over 30 seeds. Shorter is better.")
    axs = [fig.add_axes([0.16, 0.2, 0.30, 0.58]), fig.add_axes([0.62, 0.2, 0.30, 0.58])]
    cols = [ACC["teal"], ACC["indigo"], ACC["coral"], ACC["amber"]]; bars = []; txt = []
    for ax, (fp, tl) in zip(axs, (("0.0", "all agents healthy"), ("0.6", "agents may fail"))):
        mx = max(m(p, fp) for p, _ in pols) * 1.15
        ax.set_xlim(0, 110); ax.set_ylim(-0.6, 3.6); ax.invert_yaxis(); ax.set_yticks(range(4)); ax.set_yticklabels([n for _, n in pols] if fp == "0.0" else [], fontsize=10)
        ax.set_title(tl, loc="left", fontsize=11); ax.set_xlabel("mean time to detect [ticks]")
        bars.append(ax.barh(range(4), [0] * 4, color=cols, height=0.58)); txt.append([ax.text(0, j, "", va="center", fontsize=10, fontweight="bold") for j in range(4)])
    axs[1].set_yticks(range(4)); axs[1].set_yticklabels(["", "", "", ""])
    ct = caption(fig, ""); ease = lambda u: 1 - (1 - u) ** 3; n = 60
    def upd(i):
        u = ease(min(i / 44, 1))
        for a, fp in enumerate(("0.0", "0.6")):
            for j, (p, _) in enumerate(pols):
                v = m(p, fp) * u; bars[a][j].set_width(v); txt[a][j].set_position((v + 1.2, j)); txt[a][j].set_text(f"{m(p, fp):.0f}" if u > 0.5 else "")
        ct.set_text("Looking where nobody has looked recently beats a fixed beat, and the gap widens when agents fail.")
    print("gif", render_gif(fig, upd, n, os.path.join(FIG, "anim_detection.gif"), fps=14, colors=48, hold_last=16))
if __name__ == "__main__": info(); anim()
