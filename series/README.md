# Relationships and Resolution

Six short papers. Each takes one idea, proves what can be proved, and shows it in a picture you can check yourself.

| | In one line | The picture to look at |
|---|---|---|
| [1. Dodecahedral Rooms](1-dodecahedral-rooms.md) | A rotation is a room and a place in it, and the worst error has a proof | Rotations filling a dodecahedron |
| [2. Golden Cells](2-golden-cells.md) | An address on the sphere that no two machines can disagree about | Two correct programs, 46 percent apart |
| [3. One Network, Many Costumes](3-the-shape-of-a-network.md) | Most lists of weights are the same function in disguise | Three costumes, one fingerprint |
| [4. Finer Is Not Harder](4-finer-is-not-harder.md) | Write the near as a difference, and half the bits go deeper | A blank square beside the picture |
| [5. The Clock and the Thrust](5-clock-and-thrust.md) | A steady course tells you everything but the scale. A push tells you that | Three worlds, one view |
| [6. One Principle, Five Places](6-one-principle.md) | How they combine, in a boat's log of 11 bytes a second | Three logs that are one, until the engine pushes |

Read 6 first for the idea, or any one alone.

**What is new and what is not.** Most of the mathematics here is known, and each paper says where from. Ours are the combinations, the short proofs, the measurements, and the places where something did *not* work, which every paper lists. Nobody outside has reviewed them.

**Run them.** `experiments/run.sh` makes every figure and prints every number, in about two minutes:

```sh
pip install numpy scipy matplotlib torch scikit-learn
sh series/experiments/run.sh
```

The broader surveys these grew from, with more dead ends, are [What the Icosahedron Is Good For](../golden-geometry-paper.md) and [Relationships First](../relationships-first-paper.md).
