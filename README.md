# PLATO Framework — Research Papers

Peer-reviewed-quality technical papers describing the PLATO architecture.

## Papers

### [Constraint Theory](https://github.com/SuperInstance/plato-papers/blob/master/constraint-theory-paper.md)
Trading continuous precision for discrete exactness in AI knowledge substrates. 2,328 words.

- Pythagorean manifold snapping for deterministic behavior
- Tile-based knowledge substrate with ghost decay/resurrection
- 10-instinct reflex taxonomy
- 6-layer fleet interconnection protocol
- Deadband governance (P0/P1/P2)
- 72 crates, 1,650+ tests, 7 architectural layers
- 880:1 seed-to-tile compression
- ~11,000 fleet tiles

### [The Mycorrhizal Fleet](https://github.com/SuperInstance/plato-papers/blob/master/mycorrhizal-fleet-paper.md)
Multi-agent coordination without central control. 5,000 words.

### [What the Icosahedron Is Good For](https://github.com/SuperInstance/plato-papers/blob/master/golden-geometry-paper.md)
Golden-ratio geometry across the stack: sixteen claims, tested. Two were worth building. Most gave nothing, and the reasons are here.

- A rotation in 32 bits, off by 0.108 degrees at worst
- Addresses on the sphere from whole numbers alone, on cells nearly equal in size
- Why weight matrices have no geometry, and other charted rocks
- Every number comes from [`golden/run.sh`](https://github.com/SuperInstance/plato-papers/tree/master/golden)

### [Relationships and Resolution](https://github.com/SuperInstance/plato-papers/tree/master/series)
Eight short papers, one idea each, with a proof, a picture and what did not work. Start with [number six](https://github.com/SuperInstance/plato-papers/blob/master/series/6-one-principle.md), which combines the first five.

- [Dodecahedral Rooms](https://github.com/SuperInstance/plato-papers/blob/master/series/1-dodecahedral-rooms.md): rotations with a proven worst error
- [Golden Cells](https://github.com/SuperInstance/plato-papers/blob/master/series/2-golden-cells.md): addresses no two machines can disagree about
- [One Network, Many Costumes](https://github.com/SuperInstance/plato-papers/blob/master/series/3-the-shape-of-a-network.md): which part of a network's numbers says something
- [Finer Is Not Harder](https://github.com/SuperInstance/plato-papers/blob/master/series/4-finer-is-not-harder.md): half the bits, deeper
- [The Clock and the Thrust](https://github.com/SuperInstance/plato-papers/blob/master/series/5-clock-and-thrust.md): what a pilot can know, and what takes a push
- [It Must Show to Teach](https://github.com/SuperInstance/plato-papers/blob/master/series/7-it-must-show.md): a manoeuvre tells you as much as it gives away
- [The Best Push](https://github.com/SuperInstance/plato-papers/blob/master/series/8-the-best-push.md): how often the best manoeuvre reverses, with an open conjecture

### [Relationships First](https://github.com/SuperInstance/plato-papers/blob/master/relationships-first-paper.md)
What a number means when only ratios are real: the weights of a network, a deep zoom, and the view from a cockpit.

- One network, two pictures of it: 98 percent right or 37, at the same 8 bits
- 32-bit numbers that stay exact 16 orders of magnitude past where 64-bit ones fail
- What a steady clock tells a pilot, and what takes a push of the engine

## The package

```bash
pip install plato-papers
```

A small library for tracking papers and citations:

```python
from plato_papers.papers import PaperManager

manager = PaperManager()
```

## Citation

```bibtex
@techreport{digennaro2026constraint,
  title={Constraint Theory: Trading Continuous Precision for Discrete Exactness in AI Knowledge Substrates},
  author={Digennaro, Casey and Forgemaster and Oracle1 and JetsonClaw1},
  institution={SuperInstance / Lucineer},
  year={2026}
}
```

## Stats
- **2 papers**, ~7,300 words combined
- **4 authors** (2 human, 2 AI)
- **6 external citations** (Meta-Chunking, RepuNet, WEF, Bedrock)
