# Play tests

Can somebody *use* these papers? We gave them to eleven testers, AI agents on a small, cheap model. Each played an engineer or scientist with a job to do, and had the papers but **not our code**. The brief they all got is [PROTOCOL.md](PROTOCOL.md): explain it, check the two claims you depend on, build something, use it wrong once, and report where you were stuck.

**Result: eleven times "partly", never "yes".** The mathematics held every time. What was missing were recipes: a scale factor, a sign, a table, which norm. Those are now in the section *Using it* of each paper. The last four testers had papers corrected after the first seven, and found four more gaps, corrected since. Nobody has tested the final version.

## What they built

| Tester | Paper | What came out | What it needs before real use |
|---|---|---|---|
| [Drone light show](drone) | 1 | Attitude for 2,000 drones with no error over 1.5°. Its code took 22 bits. The paper's tight packing needs 21, smallest three 25 | Its encoder is slow |
| [Film-camera gimbal](gimbal) | 1 | A log with a proven 0.3° at 28 bits, 12.6 MB an hour instead of 14.4 | A C version |
| [Ocean buoys](buoys) | 2 | The same database key from Python and JavaScript in 20,940 of 20,940 cases. In 32 bits, 665 differ if the order of an addition does | It uses the plain icosahedron, so its keys are not those of our crate |
| [Star catalogue](atlas) | 2 | Python and **JavaScript versions of our exact address**, with a decoder. Equal to the reference in 10,140 of 10,140 cases, after our correction | A package |
| [Model registry](registry) | 3 | One fingerprint for 50 re-exports of a model, and repair of exports that collapse at 4 bits (10% → 91.6%) | Attention and normalization layers |
| [Hearing-aid audit](firmware) | 3 | *Same*, *different* or *cannot tell*, with a reason. Right in all full-precision tests | It cannot vouch for a 4-bit copy to within a 1% change of one weight |
| [Microscope viewer](microscope) | 4 | A rule for tiles: with the origin in 64 bits, 32-bit offsets under 31.25 mm are right to 1 nm | A real shader |
| [Whale watching](whales) | 5, 7, 8 | A planner: how far may the boat's heading swing, and what distance error to expect. 20° → 12% (median) at 1,500 m | What whales really notice. It fails if the whale turns (90% error) |
| [Voyage recorder](blackbox) | 5, 6 | A 10-byte log and a reader that finds a vessel's length after the event: 7% after a minute's push, with realistic noise | Its error bars are too small, and the boat must not roll |
| [Satellite mass](thruster) | 8 | Thruster patterns that weigh a satellite up to 7 times more precisely than firing for half the time | Fuel used during the burn |
| [Floor robot](robot) | 5, 7, 8 | Distance from one cheap camera by a wiggle: 89% within a tenth after 6 s | Real wheels |

These are mock-ups in simulation. None has touched a real drone, whale or satellite.

## What they found wrong

**The one that matters most.** The star-catalogue tester's Python and JavaScript agreed perfectly with each other, and reproduced the worked example in the paper. **97 percent of its keys were not ours.** The paper had not mentioned two scale factors, and the example was too short to show it. *A check value must be long enough to fail.* The paper now gives three, at full length.

| Found by | Problem | Now |
|---|---|---|
| Star catalogue | Scale factors 10 and 11 missing in paper 2 | Stated, with full-length check values |
| Gimbal | Six rows of the bit table in paper 1 did not fit: rounding the step down tips the count over a jump | Recounted, rounded up, counts given |
| Hearing aid | Paper 3 said "prune neurons with nothing coming in". One with a bias is a constant, and pruning it changes the outputs | Rule corrected |
| Registry | A tanh network and its false disguise get the *same* fingerprint | Warning, and a check that catches it |
| Voyage recorder | "Within 1 percent" in the abstract of paper 6 was without noise | Said so, with a table for noise |
| Robot | Paper 8 treats limits on push and on speed one at a time. Machines have both | Solved by computer, new table |
| Whales | "Hold or reverse" depends on whether the engine or the heading is limited | Both rules given |
| Satellite | The step from "what is left" to "error of the answer" was missing | Formula and table |
| Microscope | Nothing said that the reference itself must stay in 64 bits | Said so |
| Buoys | The list of faces, the order of ties and a sign were missing | Given |

One of our own corrections: the first registry tool recognized twin neurons only when they had the same scale. [`registry/twins.py`](registry/twins.py) is the test for it.

## Two referees

Before the testers, two agents on a stronger model read the papers as referees. They found some fifty points between them. The second also **proved a part of the conjecture in paper 8**, which is now Theorem 6 there, and found that a "bound" in paper 7 is none.

## Running them

Each folder stands alone. From inside it, with numpy, scipy, scikit-learn and, for two of them, Node:

| Folder | Run |
|---|---|
| drone | `test_geom.py`, then `test_all.py 22 0.009844382503192311` |
| gimbal, firmware, robot | `run.py`, `final.py`, `run.py` |
| buoys | `cells.py gen`, `cells.py run`, `node cells.mjs`, `compare.py`; `areas.py` |
| atlas | `gen_dirs.py`, `against_ours.py` |
| registry | `run.py`, `bn2.py`, `twins.py` |
| microscope | `p4_check.py`, `p4_rebase.py` |
| whales | `planner.py plan`, `planner.py reverse 29 180`, `misuse.py` |
| blackbox | `run_eval2.py` |
| thruster | `verify.py`, `mc.py` |

The code is the testers' own, kept as written except for file paths, the two scale factors in *atlas* and the twin rule in *registry*. It is quick work, meant to be read and borrowed from, not to be installed.
