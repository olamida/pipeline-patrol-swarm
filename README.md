# pipeline-patrol-swarm

![ci](https://github.com/olamida/pipeline-patrol-swarm/actions/workflows/ci.yml/badge.svg)

Decentralized patrol of a pipeline network by a **mixed fleet** (2 fast, endurance-limited
UAVs + 3 slow, unlimited UGVs) under **tamper events** and **agent failures**. Simulation only.
Motivated by pipeline/grid-asset protection in Nigeria, but the network is synthetic.

![results](figures/fig_patrol.png)

## At a glance

![Infographic summarising the pipeline-patrol-swarm results](figures/infographic.png)

![Animation: Animated from results/patrol.csv: mean ticks to detect tampering over 30 seeds.](figures/anim_detection.gif)

*Animated from results/patrol.csv: mean ticks to detect tampering over 30 seeds. Regenerate with `python experiments/make_media.py`.*

## Research context

**Problem.** Pipelines and power lines run for hundreds of kilometres, tampering and theft must be found quickly, and the patrol assets (drones with limited endurance, ground vehicles) can themselves fail. Energy-infrastructure vandalism is a stated ongoing concern of Nigeria's national oil company and security agencies (NNPC Ltd, 2026); the network here is synthetic and no operational data is used. **Decision it informs:** which patrol coordination policy gives the shortest time-to-detect, and degrades gracefully when agents fail, without a central dispatcher.

**Published methods this repository implements or compares.**
* **Multi-agent patrolling** with idleness as the performance measure (Machado et al. 2002); the **cyclic** and **partition-based** strategies compared here are the families analysed theoretically by Chevaleyre (2004).
* **Gossip / epidemic information spread** (Demers et al. 1987) for merging last-visit maps; an **idleness-greedy** target choice with claims and jitter is the decentralized policy.
* Failure and ablation studies (no jitter, message loss) to separate what comes from sharing and what from the local rule.

**Industry tools this maps to (next steps, not used here).** ROS 2 / Gazebo or PX4 SITL for UAV and UGV patrols with real dynamics; ns-3 for gossip over lossy radios; QGIS/OpenStreetMap to replace the synthetic graph with a real network layout. None is used here.

**Open research questions.**
* Why is gossip with 95% message loss (28.0 +/- 2.0) *worse* than with 100% loss (22.6 +/- 1.6)? Stale shared claims are the suspected cause; not tested.
* How much does an explicit failure detector with re-partitioning improve the `partition` baseline?
* How do risk-weighted events (hotspots) and continuous-position communication range change the ranking?


## Setup
60-node network (long backbone, branches, 3 loops), depot at the graph centre. UAV: speed 3,
120 distance units of endurance, 20-tick recharge at the depot. UGV: speed 1. 40 tamper events
per run at random nodes/times; an event is detected at the first inspection of its node.
Failures: each agent fails once with the stated probability. Policies: `random`, `partition`
(static split by node, per-agent tour), `cyclic` (one shared tour, staggered), `gossip`
(decentralized idleness-greedy from a local last-visit map merged by gossip within range 6, with
target claims).

## Results (30 seeds, mean ± 95% CI; `results/summary.md`)
| policy | agent failures | mean time-to-detect | p95 TTD (censored) | undetected |
|---|---|---|---|---|
| partition | none | 71.4 ± 3.9 | 151 ± 6 | 0.0% |
| partition | 60% | 69.1 ± 5.3 | 981 ± 306 | **34.8%** |
| cyclic | none | 27.7 ± 2.1 | 84 ± 7 | 0.0% |
| cyclic | 60% | 47.6 ± 5.4 | 152 ± 51 | 1.2% |
| gossip | none | **20.8 ± 1.1** | **55 ± 3** | 0.0% |
| gossip | 60% | 42.6 ± 5.0 | 153 ± 75 | 1.4% |

Findings, stated carefully:
1. **Static partitioning is fragile**: when agents die, their nodes are never covered (35% of events never found).
2. Without failures, gossip beats the cyclic tour (20.8 vs 27.7, CIs do not overlap). With failures,
   gossip and cyclic are **statistically indistinguishable** (42.6 ± 5.0 vs 47.6 ± 5.4).
3. **A herding bug found by ablation.** My first gossip policy was *worse* than the cyclic tour (45.0), and
   oddly got *better* when messages were dropped. Hypothesis: agents with identical shared beliefs pick the same
   target. Adding small random noise to the target score fixed it (45.0 -> 20.8). The ablation row
   `gossip-nojitter` is kept in `results/summary.md`.
4. **Communication adds little here**: with all messages dropped (`gossip-loss1.0`) the mean
   is 22.6 ± 1.6 vs 20.8 ± 1.1 with full gossip; the intervals overlap (21.0-24.2 vs 19.7-21.9). So the benefit comes
   mainly from local idleness-greedy choice, not from sharing. One result is **not explained**: 95% message loss gives 28.0 ± 2.0, *worse* than 100% loss (22.6 ± 1.6) and than 50% loss (23.3 ± 1.1), so partial information may hurt (stale shared claims are a hypothesis, untested).

## Limitations
* Synthetic network, uniform event locations; no hotspot/risk weighting, no sensing errors.
* Distance penalty β=1 and jitter=10 were tuned on separate seeds (1000-1009), reported seeds are 0-29; the
  jitter fix was found after seeing the first results.
* Failure is not detected explicitly; `partition` has no re-partitioning (a stronger baseline would).
* Comm range uses the agent's last node, not its position on an edge.
* p95 TTD treats undetected events as censored at the horizon.

## Reproduce
```bash
pip install numpy matplotlib pytest
PYTHONPATH=src python -m pytest -q tests          # 12 passed
python experiments/run_experiments.py && python experiments/summarize.py && python experiments/make_figures.py
```
MIT licensed.

## References

1. Machado, A., Ramalho, G., Zucker, J.-D. and Drogoul, A. (2002). Multi-agent patrolling: an empirical analysis of alternative architectures. *MABS 2002*.
2. Chevaleyre, Y. (2004). Theoretical analysis of the multi-agent patrolling problem. *IEEE/WIC/ACM International Conference on Intelligent Agent Technology (IAT 2004)*.
3. Demers, A. et al. (1987). Epidemic algorithms for replicated database maintenance. *ACM PODC 1987*.
4. NNPC Ltd press release (11 June 2026): NNPC Ltd and security agencies deepen collaboration against energy infrastructure vandalism. https://nnpcgroup.com/insights/press-release-nnpc-ltd-security-agencies-deepen-collaboration-against-energy-infrastructure-vandalism
