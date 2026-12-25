# What the Icosahedron Is Good For

**Golden-ratio geometry in the SuperInstance stack: sixteen claims, tested**

*2026-12-24. Every number here is printed by `golden/run.sh`, in about five minutes on two cores.*

## In short

The icosahedron, the dodecahedron and their pyramids turn up everywhere once you look for them, and that is the danger: a shape can fit a problem in a drawing and do nothing for it. We took a list of proposals for using this geometry across the stack, tested each, and followed the ones that held.

The pattern is simple. **The geometry pays when the thing you index is itself a direction or a rotation. It pays nothing when you only imagine that it is.**

Three things came out that are worth having:

1. **A rotation in 32 bits with a worst error of 0.108 degrees.** The usual way ("smallest three") has 0.271, and the best published scheme we know of has 0.168 in our copy of it.
2. **An address for every direction in space that uses whole numbers only**, the same in Rust, Python and JavaScript, on cells whose areas differ by 1.27 at most. On the plain icosahedron it is 1.99.
3. **A plain statement of what does not work**, which is most of the list, with the reason for each.

The first two are in [`constraint-theory-core`](https://github.com/SuperInstance/constraint-theory-core), module `golden`.

## 1. The one fact behind it all

Let phi = (1 + sqrt 5) / 2. Because phi squared is phi + 1, the numbers `a + b phi` with whole `a` and `b` are closed under addition and multiplication. All corners of the icosahedron and the dodecahedron are made of them, and so, with a factor 1/2, are all sixty rotations. Even the question "is a + b phi more than zero?" can be answered with whole numbers: write twice the number as t + b sqrt 5, and compare t^2 with 5 b^2.

So decisions about this geometry need no rounding. Section 3 uses that. But a length is another matter: a corner of the icosahedron has length sqrt(phi + 2), which is not of this form, so *unit* vectors are not free of square roots. The claim that one could do all of it with adds and shifts is true for the turns and the comparisons, and false for lengths.

## 2. Rotations: the dodecahedron as a room

A rotation is a point on the sphere in four dimensions, with opposite points the same. The sixty rotations of the icosahedron stand on that sphere as the 120 corners of the 600-cell. Give every rotation to the nearest of the sixty, and the sphere falls apart into equal rooms. **Each room is a dodecahedron**, slightly curved, with its faces 18 degrees from the middle and its corners 22.2.

That is a code. Write the number of the room, and then a place in the dodecahedron. The room is small, so it is nearly flat if places are measured by angle. In a flat space the lattice with the smallest gaps is the body-centred one. Rooms of 60 and a body-centred lattice in each: that is all.

The worst error, as the angle of the turn from the original to what is read back:

| Bits | Smallest three | Max-norm with cubic warp [1] | Dodecahedral rooms |
|---|---|---|---|
| 16 | 11.0° | 6.87° | **4.96°** |
| 24 | 1.73° | 1.07° | **0.700°** |
| 32 | 0.271° | 0.168° | **0.108°** |

The errors were sought by three million random rotations and then by climbing from 3,000 starts. The middle column is our own copy of [1] with the warp and the constant given there. Reference [1] measures on the quaternion sphere, which halves the angle, and prints 0.0817° for 32 bits where our copy gets 0.0839°. On that scale the rooms get 0.0542°.

How much is left to gain? For any body-centred arrangement that wasted nothing, the figure would be about 0.053°. The rooms are within 2 percent of it, so this road ends here.

**What it costs.** The code needs a table of 1.7 MB for 32 bits and 1.3 kB for 16. Writing takes about 250 ns and reading 100 to 170 ns on our machine. The others need no table and are faster. The *mean* error is only 5 percent better than the warped scheme's at 32 bits, and at 16 bits it is 5 percent worse. This is a code for when the worst case counts.

**Is it new?** The 600-cell has long been used to sample rotations evenly, for instance in [2]. We did not find it used as a code in this way, and we did not search very hard.

## 3. Directions: what the pyramids are for

To file soundings, star sights or beam angles by direction, the sphere has to be cut into cells. The best-known system, H3, starts from the icosahedron's twenty faces, and its largest cells are about 1.99 times its smallest [3]. That number is no accident: it is (1 / 0.7947)^3, the cost of a flat face whose middle is 0.7947 as far from the centre as its corners. The flat dodecahedron has the *same* number.

Raising a pyramid on each of the twelve faces changes that. With the peaks as far out as the corners there are sixty equal triangles:

| Start from | Faces | Largest cell / smallest |
|---|---|---|
| Cube, straight cuts | 6 | 5.20 |
| Icosahedron | 20 | 1.99 |
| Dodecahedron, flat | 12 | 1.99 |
| **Dodecahedron with pyramids** | **60** | **1.27** |
| Each of those halved | 120 | 1.18 |

The best height is the one where the peaks touch the sphere. The prettier solid, with all its triangles equilateral, is not the one to use here.

**Exactly the same everywhere.** Which triangle a direction falls in, and which quarter of a quarter of it, comes down to comparing numbers a + b phi. So the whole address can be found with whole numbers. The Rust, Python and JavaScript versions were written apart and agree on every one of 524 addresses, 124 of them small whole numbers, where edges and corners are common, down to cells of 7 cm on a globe the size of the Earth.

Is that worth it? The same recipe in floating point gives a different address this often:

| | 32-bit, level 10 | 32-bit, level 20 | 64-bit, level 20 |
|---|---|---|---|
| Random directions | 0.00% | 7.9% | 0.000% |
| Small whole numbers | 0.10% | 7.5% | 0.045% |

So: with 64-bit floats and measured data, hardly ever. With 32-bit floats, as on a graphics card or a small device, yes. And if addresses are hashed and compared between machines, one difference is one too many.

**When not to.** A bay, a harbour or a fishing ground is flat for this purpose. Use a plane hexagonal grid there, and none of this.

## 4. Where the hexagons went

The elevated dodecahedron, the one with sixty equilateral triangles, has a surprise in it. Six triangles meet at each of its twenty old corners, and six times 60 degrees is a full turn. **Those corners are flat.** All its curvature sits in the twelve peaks, 60 degrees each, just as in the icosahedron itself.

So it is not a new surface but the hexagonal lattice, folded in twelve places, and the three solids are one family. A triangulated sphere of this kind belongs to an Eisenstein integer h + k omega, and with T = h^2 + hk + k^2 it has 10 T + 2 corners and 20 T triangles. Biologists know it from the shells of viruses.

| T | Corners | |
|---|---|---|
| 1 | 12 | icosahedron |
| 3 | 32 | dodecahedron with pyramids: 20 + 12 |
| 9 | 92 | the same step again |
| 27 | 272 | and again |

Each step multiplies by the square root of -3, which *is* an Eisenstein integer. This is the honest bridge from the lattice in `tensor-spline` to the sphere. It says how to refine from coarse to fine without choosing anything: 12, 32, 92, 272. And it says that every step adds hexagons and never a thirteenth peak.

## 5. The weights of a network have no geometry

The largest hope was for `tensor-spline`: put the control points of a weight matrix on an icosahedron, or project a quasicrystal, and hold the same knowledge with fewer numbers. We trained a small network on handwritten digits (98.2 percent right) and asked how much of its middle weight matrix, 16,384 numbers, each layout can hold *at best*.

| Layout | Share of the energy held |
|---|---|
| The mean alone, 1 number | 1.77% |
| 16 points, Eisenstein lattice | 2.02% |
| 16 points at random | 1.92% |
| 13 points, icosahedron and centre | 1.92% |
| 32 points, icosahedron and dodecahedron | 2.17% |
| Rank 4, 1,024 numbers | 47.8% |
| Rank 16, 4,096 numbers | 82.0% |

Nearly everything any spline holds here is the mean. Without it, sixteen Eisenstein points hold 0.27 percent. **The reason has nothing to do with the choice of lattice.** The rows and columns of a weight matrix are in no particular order. Shuffle the neurons, and the network computes the same thing with a different picture. A spline assumes that neighbours are alike, and here "neighbour" means nothing. A spline can still work when the network is *trained* as a spline, because then the training makes the order. That is a constraint on what can be learned, and it should be judged by the accuracy it reaches, not by a compression ratio.

**When space is real**, the layout does matter, though not as proposed. Error in fitting smooth functions in a ball:

| Points | Cubic | Face-centred | Body-centred | Quasicrystal | Random |
|---|---|---|---|---|---|
| 64 | 1.62% | 0.91% | 0.97% | 1.02% | 1.12% |
| 125 | 0.11% | 0.07% | 0.07% | 0.06% | 0.06% |

- Leaving the cubic grid is worth a third to a half of the error. That is the real finding, and it is an old one.
- The quasicrystal does as well as the plain lattices and no better. It spreads aliasing about; it does not remove it.
- An icosahedron and its centre, 13 points, do not replace a 3 x 3 x 3 grid. Their error is two to three times larger. The cuboctahedron, which also has twelve neighbours and *does* fill space, is as good as the icosahedron.

**Six dimensions into three.** A function of six variables cannot be read off a three-dimensional projection. For smooth functions with no preferred direction, 69 percent of the variance is lost on average, whatever is done afterwards.

## 6. Folding by 120

The icosahedron has 120 symmetries, counting mirrors. If a function is the same under all of them, one part in 120 tells everything. If it is not, folding destroys it. Of the 961 spherical harmonics up to degree 30, seventeen survive all sixty rotations, and between degree 0 and degree 6 there are *none*. In our test a generic smooth function on the sphere lost all its variance.

Folding is right for symmetric things, and as a step in an address where the fold itself is written down. That is what section 2 does: the room number is the fold.

**It does not work for Pythagorean quadruples.** The idea was to store the exact points with a^2 + b^2 + c^2 = d^2 in one part of 120 and turn them as needed. But a turn of 72 degrees takes (1, 2, 2)/3 to (0.142, 0.976, -0.167), which is no fraction at all. No rotation of order five keeps fractions fractions. The true limit is 48, from changing signs and order, and for d below 60 the saving is 43.6.

## 7. Zero drift has a price

"Exact" and "small" cannot both be had for ever. Exact turns by fractions combine without error, and the numbers grow without end: the denominator had 24 bits after ten turns, 233 after a hundred, 2,322 after a thousand. The turns of a finite group never grow, and the icosahedron's sixty are the largest such set, apart from those that keep an axis in place.

Meanwhile 32-bit floats, with the length put right after each turn, were off by 0.0009 degrees after a hundred thousand turns. Drift is seldom the reason to want exactness. *Agreement between machines* is.

**A finer exact set that did not pay.** Parzanchevski and Sarnak [4] add one special half turn to the sixty and get rotations that fill the space as well as could be hoped in the long run, each with one shortest spelling, and Blackman and Stier [5] show how to find it. We built them with whole numbers: 60, then 3,600, then 212,400 rotations, as the theory says, none needing a number above 64. As a code at that size, though, their worst gap is 3.50 degrees on the quaternion sphere against 3.08 for as many rotations taken at random. The promise is about long words. Ours are short.

## 8. E8, by way of the icosahedron

The 120 icosians and their multiples by phi, 240 in all, are the shortest vectors of the lattice E8 when lengths are measured the right way. We checked it: the inner products come out 2, 1, 0, -1, -2 in the numbers 1, 56, 126, 56, 1. So the best packing in eight dimensions can be written in golden numbers.

E8 is already used to store the weights of language models at two bits each [6]. This is a real way for this family of shapes to save memory, and it works because it asks nothing of the weights but that they look like noise. In our small test:

| 2 bits a weight | Error on Gaussian noise | Error on the weights | Accuracy |
|---|---|---|---|
| Best scalar | 0.117 | 0.132 | 96.6% |
| Best scalar, after a random rotation | 0.117 | 0.124 | 94.5% ± 1.6 |
| E8, after a random rotation | **0.091** | **0.099** | 96.2% ± 1.0 |
| All 32 bits | | | 98.2% |

E8 has the smallest error by a quarter. On a network this small that did *not* turn into better accuracy. The golden numbers themselves add nothing to the arithmetic here. They are a way to see why the lattice is there.

## 9. Frames and fleets

**The pyramids do brace the frame.** The dodecahedron's thirty edges alone are floppy. With pyramids there are 32 corners and 90 edges, and 90 is exactly 3 x 32 - 6, the least that can be rigid. We computed the rank, and it is rigid. Two cautions. That count is the same for *every* surface made of triangles, so it is not special to this one. And exactly enough means nothing to spare: take away any one edge and it moves. If the pyramids are pressed flat, twelve loose movements appear.

**It has holonomy.** A gauge carried round one of the peaks comes back turned by 60 degrees. The turns of all peaks add up to two full ones, as they must on any closed surface of this kind. No triangulated sphere is free of it.

**Twelve nodes in a fleet.** The icosahedron as a network has five links to a node, needs three hops at most, and stays whole when any four nodes fail. All true. But with the same twelve nodes and five links each, a ring where everyone also knows the second neighbour and the node opposite does it in *two* hops, and stands the same four failures. The dodecahedron, with three links to a node, needs five hops, not three, and stands two failures.

## 10. The list

| Claim | Verdict |
|---|---|
| All corners and turns are whole numbers in phi | True for the unscaled corners and, doubled, for the turns. Lengths need roots |
| Bit-identical cells on the sphere in any language | **True, built** |
| Pyramids give more even cells | **True**: 1.27 against 1.99 |
| Cells "without distortion" | False. Less is not none |
| Icosahedral structure for storing rotations | **True, built** |
| E8 for storing weights | True, known, small gain here |
| 13 icosahedral points in place of 27 | False: two to three times the error |
| Icosahedral lattice for weight matrices | No gain. Weights have no neighbours |
| Quasicrystal removes aliasing | False. As good as a plain lattice |
| Six dimensions through a three-dimensional spline | False in general |
| 120-fold compression | Only for what is already symmetric |
| Pythagorean quadruples folded 120 times | False. At most 48 |
| Coarse to fine by duality, with nothing to choose | True: 12, 32, 92, 272, by Eisenstein integers |
| The elevated dodecahedron is rigid | True, with nothing to spare |
| ... and has zero holonomy | False |
| Best small network for a fleet | False. A braided ring beats it by a hop |

## What to do next

- Read the exact cells on a device that has only whole numbers. That is what they are for.
- Store real attitude data from a boat with the rotation code, and see whether the worst case is where it hurts.
- The cells for aggregating soundings by beam angle, where the sphere is real.
- For `tensor-spline`: train splines on layers whose rows and columns *do* have an order, such as positions in time or space, and compare at equal size with low rank.

## References

1. C. Faber, *Compression of Uniformly Distributed Unit Quaternions*, [arXiv:2610.22052](https://arxiv.org/abs/2610.22052).
2. N.-T. D. Loh and V. Elser, *A reconstruction algorithm for single-particle diffraction imaging experiments*, appendix C, [arXiv:0904.2581](https://arxiv.org/abs/0904.2581).
3. *Constructing Efficient Mesh-Based Global Grid Systems with Reduced Distortions*, [ISPRS Int. J. Geo-Inf. 13(11), 373](https://www.mdpi.com/2220-9964/13/11/373). It lists 1.9928 for H3.
4. O. Parzanchevski and P. Sarnak, *Super-Golden-Gates for PU(2)*, [arXiv:1704.02106](https://arxiv.org/abs/1704.02106).
5. T. Blackman and Z. Stier, *Fast Navigation with Icosahedral Golden Gates*, [arXiv:2205.03007](https://arxiv.org/abs/2205.03007).
6. A. Tseng, J. Chee, Q. Sun, V. Kuleshov and C. De Sa, *QuIP#: Even Better LLM Quantization with Hadamard Incoherence and Lattice Codebooks*, [arXiv:2402.04396](https://arxiv.org/abs/2402.04396).
