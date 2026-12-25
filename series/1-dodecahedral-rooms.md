# Dodecahedral Rooms

**A rotation code with a proven worst error**

*Paper 1 in [the series](README.md). 2026-12-24. The numbers are printed by [`experiments/p1_rooms.py`](experiments/p1_rooms.py), and those that compare codes by [`golden/rot.c`](../golden/rot.c) (`golden/run.sh`), which gives arcs, half the turns used here.*

**Abstract.** The sixty rotations of the icosahedron divide all rotations into sixty equal rooms, and each room is a dodecahedron. A rotation can be written as the number of its room and a point of a body-centred cubic lattice inside it. We prove a bound on the worst error, account for the distance to the best that any code could do, and compare with two codes in common use. At 32 bits the worst error is 0.108 degrees, against 0.271 for "smallest three". On average the gain is small, and below 20 bits there is none.

![Rotations fill a dodecahedron; worst error against the bound](figures/1-rooms.png)

## 1. Setting

A rotation is a unit quaternion $`q`$, with $`q`$ and $`-q`$ the same. The unit quaternions are the sphere $`S^3`$. If two rotations are an arc $`r`$ apart on $`S^3`$, the turn from one to the other is $`2r`$. **We give turns, in degrees.**

Let $`G`$ be the 60 rotations of the icosahedron. As quaternions they are 120 points, the binary icosahedral group, and the corners of the 600-cell.

## 2. The room is a dodecahedron

**Proposition 1.** The rotations at least as near to "no turn" as to any other element of $`G`$ form a regular spherical dodecahedron. Its faces are an arc $`\pi/10`$ from the middle. All sixty rooms are congruent.

*Proof.* The nearest elements of $`G`$ to $`1`$ are the twelve with real part $`\varphi/2 = \cos(\pi/5)`$, two along each of the six axes through corners of the icosahedron. The points nearer to $`1`$ than to one of them lie on one side of the great sphere halfway, at arc $`\pi/10`$. Seen from the middle of $`S^3`$ (project $`q`$ to $`t = \mathrm{Im}\,q/\mathrm{Re}\,q`$), great spheres become flat planes, so the twelve conditions read $`t\cdot f_i \le \tan(\pi/10)`$: a regular dodecahedron. That the remaining elements cut nothing further off is the classical fact that the 120-cell, whose 120 cells are dodecahedra, is dual to the 600-cell [1]. Multiplying by an element of $`G`$ is an isometry, carries $`1`$ to that element, and carries room to room. ∎

*Check.* For 400,000 points, "inside the dodecahedron" and "nearest to no turn" never disagreed. The picture on the left shows 500 random rotations.

## 3. The code

Write $`q = g \cdot \exp(v)`$ with $`g \in G`$ its room and $`v \in \mathbb{R}^3`$, $`\exp(v) = (\cos|v|,\ \sin|v|\,v/|v|)`$. Round $`v`$ to the nearest point of the lattice $`L_s = s\cdot\{x \in \mathbb{Z}^3 : x_1, x_2, x_3 \text{ all even or all odd}\}`$. Store $`g`$ and the lattice point.

**Theorem 2.** The turn between a rotation and its decoded value is at most $`\sqrt5\,s`$.

*Proof.* The lattice is body-centred cubic with cube edge $`2s`$. Its farthest points from any lattice point are at $`\sqrt5/4`$ of the edge, that is $`\tfrac{\sqrt5}{2}s`$. So $`|v - v'| \le \tfrac{\sqrt5}{2}s`$. The map $`\exp`$ does not lengthen: in polar coordinates the straight metric is $`dr^2 + r^2 d\Omega^2`$ and the sphere's is $`dr^2 + \sin^2\! r\, d\Omega^2`$, which is never larger. The straight segment from $`v`$ to $`v'`$ is therefore carried to a path no longer than itself. Multiplying by $`g`$ changes no distance. A turn is twice the arc. ∎

*Check.* Over 200,000 pairs, arc divided by straight distance lay between 0.975 and 1.000000.

The bound is attained. The point $`0`$ has a farthest neighbour hole straight out along a radius, where $`\exp`$ keeps lengths. At every size we tried, the largest error found was within 0.03 percent of it.

## 4. How far from a bound nobody can reach?

**Proposition 3.** Any code with $`N`$ values has a rotation whose error is at least the turn $`2\,(3\pi/4N)^{1/3}`$ radians.

*Proof.* Balls of radius $`r`$ round the $`N`$ values must cover the space of rotations, whose volume is $`\pi^2`$. A ball in $`S^3`$ has volume less than $`\tfrac43\pi r^3`$. ∎

Balls that cover space must overlap, so nobody can reach this. The dashed line in the figure is this bound. Rooms end up **1.156 times** above it at 32 bits, and every part of that is accounted for:

| Where it goes | Factor in volume |
|---|---|
| A body-centred lattice covers space 1.4635 times over. No lattice does better [2] | 1.4635 |
| The room in straight coordinates is a little larger than on the sphere | 1.024 |
| We store flat walls. The true walls curve inwards | 1.022 |
| Lattice points whose cells stick out through a wall | 1.009 |
| Together, cube root | **1.156** |

The third line is waste, and we found it by writing this table. Testing against the curved wall would bring 1.156 down to 1.148, an error 0.7 percent smaller. We have not done it.

## 5. Against the usual codes

"Smallest three" drops the largest component and stores the others evenly. The second is the best cube-map variant in [3]. Worst error as a turn, in degrees:

| Bits | Smallest three | Max-norm, warped | **Rooms** | Bound for any code |
|---|---|---|---|---|
| 16 | 11.0 | 6.87 | **4.96** | 3.78 |
| 24 | 1.73 | 1.07 | **0.700** | 0.596 |
| 32 | 0.271 | 0.168 | **0.108** | 0.094 |

![Errors of a million random rotations at 16 bits](figures/1-errors.png)

The shape of the errors says it best. At 16 bits, rooms stop at 4.96 degrees. Smallest three goes over that for 7.4 percent of rotations, and on to 11. (The worst cases are rare, so we search for them by walking uphill from bad ones.)

**Where rooms do not win.**

- **On the average, in few bits.** At 16 bits the mean is 3.28 degrees, against 3.11 for max-norm and 3.45 for smallest three. At 12 bits it is the largest of the three. From 20 bits on rooms have the smallest mean too, but not by much: at 32 bits 0.0716, against 0.0758 and 0.0842.
- **On a boat that only rolls about upright.** In our simulated seaway at 12 bits, smallest three had the smaller mean (8.0 against 9.8) *and* the smaller worst (13.1 against 14.1). A code that is even everywhere has no advantage for one that stays where another happens to be good. From 16 bits on, rooms had the smaller worst error here too.
- **On work.** Finding the room takes sixty dot products, and the points of a room need a table (1.7 MB at 32 bits in our Rust version).

Use rooms when a bound must hold for every attitude. Otherwise the simple codes are good.

## 6. Using it

**The sixty rotations.** Take all $`(\pm1,0,0,0)`$ and its rearrangements, all $`(\pm\tfrac12,\pm\tfrac12,\pm\tfrac12,\pm\tfrac12)`$, and all *even* rearrangements of $`\tfrac12(\pm\varphi, \pm1, \pm1/\varphi, 0)`$. That is 120, in 60 pairs $`\pm g`$. Keep one of each pair, in an agreed order.

**Write.** (1) The room is the $`g`$ with the largest $`|g\cdot q|`$. (2) $`r = \bar g\,q`$; if its real part is negative, take $`-r`$. (3) $`v = \mathrm{atan2}(|\mathrm{Im}\,r|, \mathrm{Re}\,r)\ \mathrm{Im}\,r/|\mathrm{Im}\,r|`$. (4) Round $`v/s`$ to the nearest all-even and the nearest all-odd triple, and keep the nearer one.

**Read.** $`q = g\,(\cos|v|, \sin|v|\,v/|v|)`$ with $`v = s\,x`$.

**How many bits?** The number of codes is 60 times the number $`K`$ of lattice points kept in a room, so $`\lceil\log_2 60K\rceil`$ bits. Two ways to keep them:

- *Simple.* $`v`$ is never longer than 0.38814, and never beyond 0.3649 along an axis. So store three whole numbers, but the common parity only once. This wastes a bit or two, and needs no table. [Paper 6](6-one-principle.md) does it in 40 bits.
- *Tight.* Number only the points $`x`$ whose cells touch the dodecahedron: $`s\,|x\cdot f_i| \le \pi/10 + 1.113516\,s`$ for all six axes $`f_i = (\varphi, \pm1, 0)/\sqrt{\varphi^2+1}`$ and their cyclic shifts, that is $`(0.850651, \pm0.525731, 0)`$ and so on. (1.113516 is how far a cell reaches towards such an axis.) With the smallest step that still fits, this gives:

| Bits | Step $`s`$ | Places $`K`$ in a room | Worst turn, proven | Smallest three, worst found |
|---|---|---|---|---|
| 12 | 0.1167571 | 65 | 14.96° | 27.2° |
| 16 | 0.0386918 | 1,027 | 4.96° | 11.0° |
| 20 | 0.0141951 | 17,331 | 1.82° | 4.37° |
| 21 | 0.0111436 | 34,771 | **1.43°** | 3.50° |
| 22 | 0.0087709 | 69,863 | 1.12° | 2.72° |
| 23 | 0.0069145 | 139,711 | 0.886° | 2.15° |
| 24 | 0.0054622 | 279,385 | 0.700° | 1.73° |
| 25 | 0.0043183 | 558,803 | 0.553° | **1.36°** |
| 26 | 0.0034169 | 1,117,929 | 0.438° | 1.08° |
| 27 | 0.00270489 | 2,236,905 | 0.347° | |
| 28 | 0.00214269 | 4,473,761 | 0.275° | 0.687° |
| 32 | 0.00084645 | 71,582,113 | 0.108° | 0.271° |

[`experiments/rooms_count.py`](experiments/rooms_count.py) counts them. **Do not round the steps down.** The count jumps at certain steps, and the best step sits just above such a jump. An earlier table here gave six digits, and in six of its rows the codes no longer fitted. A tester counted them.

*Example.* A fleet of 2,000 drones reports attitude ten times a second, and an error over 1.5 degrees sets off a false alarm. Smallest three needs 25 bits, rooms 21. That is 80 kbit/s less, 8 percent of a 1 Mbit/s channel. A camera gimbal that logs 1,000 attitudes a second with a promise of 0.3 degrees needs 28 bits: 12.6 MB an hour, against 14.4 MB with smallest three in whole bits. (From the [play tests](playtests/README.md).)

## 7. What was known

The 600-cell has been used to sample rotations evenly, for instance in [4]. The covering property of the lattice is Bambah's [2]. We did not find this combination used as a code, and we did not search exhaustively.

## Code

`TurnCode` in the [`golden` module](https://github.com/SuperInstance/constraint-theory-core) of constraint-theory-core writes a rotation in 12 to 32 bits this way.

## References

1. S. Schleimer and H. Segerman, *Puzzling the 120-cell*, [arXiv:1310.3549](https://arxiv.org/abs/1310.3549).
2. R. P. Bambah, *On lattice coverings by spheres*, 1954; a second proof in E. S. Barnes, *The covering of space by spheres*, [Canad. J. Math. 8, 1956](https://doi.org/10.4153/CJM-1956-033-4).
3. C. Faber and others, *Compression of Uniformly Distributed Unit Quaternions*, [arXiv:2610.22052](https://arxiv.org/abs/2610.22052).
4. N.-T. D. Loh and V. Elser, *A reconstruction algorithm for single-particle diffraction imaging experiments*, appendix C, [arXiv:0904.2581](https://arxiv.org/abs/0904.2581).
