# Relationships and Resolution

Eight short papers. Each takes one idea, proves what can be proved, and shows it in a picture you can check yourself.

| | In one line | The picture to look at |
|---|---|---|
| [1. Dodecahedral Rooms](1-dodecahedral-rooms.md) | A rotation is a room and a place in it, and the worst error has a proof | Rotations filling a dodecahedron |
| [2. Golden Cells](2-golden-cells.md) | An address on the sphere that no two machines can disagree about | Two correct programs, 46 percent apart |
| [3. One Network, Many Costumes](3-the-shape-of-a-network.md) | Every network has endless disguises, and one common form | Three costumes, one fingerprint |
| [4. Finer Is Not Harder](4-finer-is-not-harder.md) | Write the near as a difference, and half the bits go deeper | A blank square beside the picture |
| [5. The Clock and the Thrust](5-clock-and-thrust.md) | A steady course tells you everything but the scale. A push tells you that, with one curious exception | Three worlds, one view |
| [6. One Principle, Five Places](6-one-principle.md) | How they combine, in a boat's log of 11 bytes a second | Three logs that are one, until the engine pushes |
| [7. It Must Show to Teach](7-it-must-show.md) | A manoeuvre tells you as much as it gives away | A wild weave that learns nothing |
| [8. The Best Push](8-the-best-push.md) | How often the best manoeuvre reverses: proved where boats need it, a conjecture beyond | Three limits, three manoeuvres |

Papers 1 to 5 are the parts and 6 puts them together. Papers 7 and 8 go on from paper 5, into questions for which we found no complete published answer.

Read 6 first for the idea, or any one alone.

**Want to use something?** Each paper has a section *Using it*. In [`playtests/`](playtests/README.md) eleven testers tried, from drones to whales, with their code and everything that went wrong.

**What is new and what is not.** Most of the mathematics here is known, and each paper says where from. Ours are the combinations, the short proofs, the measurements, and the places where something did *not* work, which every paper lists. A second AI agent refereed the drafts and found many mistakes, which are corrected. No person outside has reviewed them.

**Run them.** `experiments/run.sh` makes every figure and prints the numbers, in about seven minutes. Two tables come from the older scripts [`golden/run.sh`](../golden/run.sh) (codes compared, paper 1) and [`relative/run.sh`](../relative/run.sh) (zoom against many digits, paper 4). `experiments/p8_knots.py` tries to break the conjecture of paper 8 and takes longer.

```sh
pip install numpy scipy matplotlib torch scikit-learn mpmath sympy
sh series/experiments/run.sh
```

The broader surveys these grew from, with more dead ends, are [What the Icosahedron Is Good For](../golden-geometry-paper.md) and [Relationships First](../relationships-first-paper.md).
