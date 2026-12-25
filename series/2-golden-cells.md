# Golden Cells

**Addresses on the sphere that no two machines can disagree about**

*Paper 2 in [the series](README.md). 2026-12-24. The numbers are printed by [`experiments/p2_cells.py`](experiments/p2_cells.py) and, for section 6, [`p2_bits.py`](experiments/p2_bits.py) and the Rust crate.*

**Abstract.** Dividing the sphere into triangles, and those into smaller ones, gives every direction an address. Computed in floating point, that address depends on the machine: in our test two correct 32-bit programs, differing only in the order of an addition, gave different addresses to 4.4 percent of directions after 20 cuts and to 46 percent after 24. The corners of the icosahedron are whole numbers in the golden ring, where signs can be decided exactly. We prove that the address then depends on the direction alone, give the size of the numbers needed, and prove a formula for how uneven the cells are.

![Cells coloured by area, and how often two machines disagree](figures/2-cells.png)

## 1. Setting

Let $`\varphi = (1+\sqrt5)/2`$. The golden ring $`\mathbb{Z}[\varphi]`$ is the set of numbers $`a + b\varphi`$ with whole $`a, b`$. Sums and products stay in it, because $`\varphi^2 = \varphi + 1`$. The corners of the icosahedron are $`(0, \pm1, \pm\varphi)`$ and its cyclic shifts.

A direction is three whole numbers $`d`$, not all zero. For a triangle with corners $`p_1, p_2, p_3`$ and $`d = \sum w_i p_i`$, the direction passes through the triangle when all $`w_i \ge 0`$. Multiplied by the determinant, the $`w_i`$ are in the golden ring.

## 2. Signs without rounding

**Lemma 1.** Put $`t = 2a + b`$. Then $`2(a + b\varphi) = t + b\sqrt5`$. If $`t`$ and $`b`$ do not have opposite signs, the sign is theirs. If they do, it is the sign of $`t`$ when $`t^2 > 5b^2`$, and of $`b`$ when $`t^2 < 5b^2`$. Equality happens only for $`a = b = 0`$.

*Proof.* The first part is arithmetic. For opposite signs, compare $`|t|`$ with $`|b|\sqrt5`$ by squaring. $`t^2 = 5b^2`$ with $`b \ne 0`$ would make $`\sqrt5`$ a fraction. ∎

Two multiplications and a comparison of whole numbers. Nothing is rounded.

## 3. The address

To cut a triangle into four, let $`S = w_1 + w_2 + w_3`$. If some $`2w_i \ge S`$, go to the corner triangle $`i`$, with new weights $`2w - S e_i`$. Otherwise go to the middle one, with $`S - 2w`$. In both cases the new weights are not negative and their sum is again $`S`$. **Every cut is the same step**, on whole numbers. The address is the number of the face and the list of choices.

**Theorem 2.** The address depends only on the direction: $`\mathrm{cell}(kd, n) = \mathrm{cell}(d, n)`$ for every whole $`k > 0`$. Every program that follows the rule, with integers wide enough, gives the same address.

*Proof.* All weights and $`S`$ are linear in $`d`$, so $`k`$ multiplies every quantity whose sign is tested. By Lemma 1 the tests are exact. Ties are settled by the order of the faces and corners, which is part of the rule. ∎

**Proposition 3.** The numbers grow by at most one bit a cut, plus a constant.

*Proof.* The value $`w`$ stays between $`0`$ and $`S`$. But $`w = a + b\varphi`$ has a companion $`\bar w = a + b(1-\varphi)`$, and from $`w \to 2w - S`$ or $`S - 2w`$ follows $`|\bar w_n| + |\bar S| \le 2^n(|\bar w_0| + |\bar S|)`$. Both $`a`$ and $`b`$ are bounded by a constant times $`|w| + |\bar w|`$. ∎

*Check.* For directions of 24 bits, the largest number had 32, 41, 49 and 57 bits after 0, 8, 16 and 24 cuts. That is what exactness costs, and why the test in Lemma 1, which squares, uses 128 bits. All 2,000 directions made 7,919 times as long kept their address.

## 4. Two machines

We wrote the same recipe in 32-bit floating point, twice: one adds the three products from the left, the other from the right. Both are correct programs, and compilers and processors choose between them freely.

| Cuts | The two disagree | One of them is wrong |
|---|---|---|
| 12 | 0.01% | 0.00% |
| 16 | 0.34% | 0.60% |
| 20 | 4.4% | 7.2% |
| 24 | 46% | 72% |

20,000 directions; the last column uses 4,000 of them. If the address is a key, a hash or a name for a place, two boats have then stored the same thing in two places. The Rust, JavaScript and Python versions of the exact rule give the same address for all 524 test directions of [the module's test file](https://github.com/SuperInstance/constraint-theory-core).

*To be fair:* in 64 bits the trouble is rare at this depth. In [an earlier test](../golden-geometry-paper.md) nothing differed at 20 cuts for random directions, and 0.045 percent did for directions given by small whole numbers, which often lie on or near an edge. Rare is harder to find than frequent.

## 5. How even are the cells?

**Theorem 4.** Let a flat triangle lie at distance $`d`$ from the centre of the sphere, with the foot of the perpendicular inside it and its farthest corner at distance $`R`$. Cut it $`n`$ times into equal triangles and project them on the sphere. As $`n`$ grows, the ratio of the largest cell to the smallest tends to $`(R/d)^3`$.

*Proof.* A small flat piece of area $`dA`$ at distance $`r`$ is seen under the solid angle $`d\Omega = \cos\theta\, dA / r^2 = (d/r^3)\, dA`$. All pieces have the same $`dA`$, so the ratio is $`(r_{\max}/r_{\min})^3`$, with $`r_{\min} = d`$ and $`r_{\max} = R`$. ∎

So evenness has nothing to do with how fine the cells are. It is decided by how far the solid is from round. For the icosahedron, $`(R/d)^3 = 1.993`$. The dodecahedron alone is worse, but its corners are in the ring too. We raise a pyramid on each of its twelve faces (its peak points to a corner of the icosahedron), until the peaks are as nearly as far out as the corners as the small numbers 10 and 11 allow (19.02 against 19.05). That gives 60 equal triangles, and after many cuts **1.275**. Measured: 1.93 after five cuts and 1.24 after four, on their way there. The picture shows both.

## 6. All the cuts at once

*Added 2026-12-24, after the paper went back to the engine room. Checked by [`experiments/p2_bits.py`](experiments/p2_bits.py).*

The rule cuts $`n`$ times, one after another. It does not have to. Let $`x_i = w_i/S`$, so that $`x_0 + x_1 + x_2 = 1`$, and let $`X_i`$ be the first $`n`$ binary places of $`x_i`$, read as a whole number.

**Theorem 5.** If no $`2^n x_i`$ is whole (the direction is not on an edge), then the digits of the address, in two bits each, are

```math
\text{high} = \overline{X_0 \oplus X_1}, \qquad \text{low} = \overline{X_0 \oplus X_2},
```

place by place, where $`\oplus`$ is exclusive or and the bar turns every bit round.

*Proof.* Let $`y`$ be the weights after some cuts, divided by $`S`$. They add up to 1, so at most one is more than $`\tfrac12`$, and so at most one has a first binary place of 1. If it is $`y_i`$, the cut goes to corner $`i`$, and the new weights are $`2y - e_i`$: every number loses its first place. If there is none, the cut goes to the middle, and the new weights are $`1 - 2y`$: every number loses its first place, and *all later places turn round*, in all three together. So the first places of $`y`$ are the next places of $`x`$, either as they are or all three turned. Whichever it is, three equal bits mean the middle, digit 3, and otherwise the one that differs from the other two is the corner. Turning all three changes neither $`X_0 \oplus X_1`$ nor $`X_0 \oplus X_2`$. The four cases (equal; 0, 1 or 2 differs) give 11, 00, 01, 10. ∎

The middle triangle is upside down. The loop has to remember that, and exclusive or does not care.

**And back.** The bit of $`X_i`$ is 1 where the digit is $`i`$, turned round if the number of 3s before it is odd. The three numbers add up to $`2^n - 1`$ in a cell that stands like its triangle and to $`2^n - 2`$ in one upside down. Its neighbour across from corner $`i`$ has $`X_i - 1`$ in the first case and $`X_i + 1`$ in the second, and the other two unchanged. (Where $`X_i = 0`$, the neighbour is in the next triangle.)

**Check.** In whole numbers, 20,000 random directions with 1 to 26 cuts: all the same as the loop. Of the 2,196 directions with whole numbers from -6 to 6, the 1,800 on no edge are all the same. **On an edge the theorem does not hold**: 84 of the other 396 differ, because there the rule goes by the order of the corners, which the bits do not know.

**What it is worth.** In the Rust crate an address at 26 cuts went from 2.0 microseconds to 0.075, and the three neighbours from 6.2 to 0.03. The shares are computed in 64-bit floating point and used only when they are further from an edge than its error can reach. Otherwise the loop with whole numbers decides. That was 111 of 20 million random directions. So the address is still exact, and nearly always free of the price in Proposition 3.

**What was known.** Finding the neighbours in constant time, with a few operations on bits, is Lee and Samet's, from 2000 [3], by another way: they carry a one through the address itself. The conversion between addresses and positions that we looked at [2] goes level by level. We did not see the two exclusive ors in a short search, but they are simple enough that somebody may well have them.

## 7. Using it

The proofs hold for any list of triangles with corners in the ring. **Which list, and in which order, is part of the address**, and two programs must share it. Ours is in two small files:

- [`golden_tables.json`](experiments/golden_tables.json): 12 peaks, 20 corners, and 60 triangles in order. A triangle $`(i, j, k)`$ means peak $`i`$ and corners $`j`$ and $`k`$. Numbers $`[a, b]`$ stand for $`a + b\varphi`$. (The list of turns belongs to paper 1.)
- [`golden_cells.py`](experiments/golden_cells.py): the whole rule. Copy it, or translate it line by line.

The points at which a first try goes wrong. Two testers built this from the paper alone, and each of these cost one of them time:

1. **The heights 10 and 11.** The file holds the bare solids. **Multiply peaks by 10 and corners by 11 first**, so $`p_1 = 10\cdot\text{peak}_i`$, $`p_2 = 11\cdot\text{corner}_j`$, $`p_3 = 11\cdot\text{corner}_k`$. Without this everything still works, the keys look right, and they are *other keys*. An earlier version of this paper did not say so. A tester then had Python and JavaScript agree perfectly with each other, passed our short example, and differed from us in 97 percent of directions.
2. **The sign of the determinant.** The weights are $`w_1 = (p_2\times p_3)\cdot d`$, and so on round. This is right when $`p_1\cdot(p_2\times p_3) > 0`$, as it is for all sixty triangles of the file. With a list of your own, turn the signs where it is negative.
3. **Ties.** Of the faces with all $`w_i \ge 0`$ take the *first* in the list. Of the corners with $`2w_i \ge S`$ take the *first*. Zero counts as not negative.
4. **The number.** $`\text{level}\cdot2^{59} + \text{face}\cdot4^{\text{level}} + \text{digits}`$. A digit is 0, 1 or 2 for a corner and 3 for the middle, and the first cut is the most significant. This fits 64 bits up to 26 cuts.
5. **Use whole numbers wide enough**: 128 bits, `BigInt` in JavaScript. Python does it by itself.

**Check yours against these**, to the last digit, with 20 cuts:

| Direction | Face | Digits | Address |
|---|---|---|---|
| $`(3, -1, 2)`$ | 11 | 01120212031131223300 | 11529227235826719472 |
| $`(1, 2, 3)`$ | 3 | 02210121032232113300 | 11529218521120302576 |
| $`(-5, 7, 11)`$ | 1 | 32023013102301020233 | 11529217119586292271 |

The [test file of the Rust crate](https://github.com/SuperInstance/constraint-theory-core) has 524 more, among them ties and edges.

**Back to a direction.** Start with the weights $`(\tfrac13,\tfrac13,\tfrac13)`$ of the middle of the cell and undo the cuts, last digit first: for a corner $`i`$, $`w \to (w + e_i)/2`$. For the middle, $`w \to (1 - w)/2`$. Then $`d = \sum w_ip_i`$, with the factors 10 and 11.

**When you count things in cells, divide by the area.** Even with the pyramids, equal density gives counts that differ by up to 1.27 times. On the plain icosahedron half the cells are more than 10 percent off the mean.

**If you must stay with floating point,** fix the order of operations. A tester's Python and JavaScript agreed on all of 20,940 directions, in 32 and in 64 bits, as long as both added in the same order. With different orders, 665 differed.

## 8. What was known

Triangular grids on the icosahedron are old and well studied, and other grids are more even or have hexagons: [1] compares many, and says the hexagonal grid H3 has cells that differ nearly twofold. Exact arithmetic in quadratic fields is standard. What we add is putting them together, so that the *address* is exact, and the pyramids that keep it so.

## 9. Limits

- The input must be whole numbers. Turning a measured direction into three integers is itself a rounding, and two sensors that measure differently will still disagree. What is removed is the disagreement about the *same* numbers.
- Neighbouring places can have very different addresses, as in any tree of this kind.
- A cell is a triangle, so distances to its neighbours are of three kinds.

## Code

`Cell` in the [`golden` module](https://github.com/SuperInstance/constraint-theory-core) of constraint-theory-core. [`experiments/golden_cells.py`](experiments/golden_cells.py) is the whole rule in seventy lines of Python.

## References

1. *Constructing Efficient Mesh-Based Global Grid Systems with Reduced Distortions*, [ISPRS Int. J. Geo-Inf. 13(11), 373](https://www.mdpi.com/2220-9964/13/11/373).
2. *Encoding Conversion Algorithm of Quaternary Triangular Mesh*, [ISPRS Int. J. Geo-Inf. 11(1), 33](https://www.mdpi.com/2220-9964/11/1/33).
3. M. Lee, H. Samet, *Navigating through Triangle Meshes Implemented as Linear Quadtrees*, [ACM Trans. Graphics 19(2)](https://doi.org/10.1145/343593.343598).
