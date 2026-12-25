# Finer Is Not Harder

**Writing the near as a difference from one exact place**

*Paper 4 in [the series](README.md). 2026-12-24. Every number is printed by [`experiments/p4_zoom.py`](experiments/p4_zoom.py); the table in section 4 by [`relative/zoom.py`](../relative/zoom.py).*

**Abstract.** Zooming in seems to need ever more digits. It does not, if one place is written exactly and all others as differences from it. We state why, for any repeated polynomial step, and show it on the Mandelbrot set. At a width of $`10^{-20}`$, 64-bit absolute numbers give an empty square and 32-bit differences give the picture. At the point we chose, the picture itself does not change on the way down either: at three widths, $`6\cdot10^{-17}`$, $`4\cdot10^{-50}`$ and $`10^{-127}`$, each view turned to match, it was the same at every pixel once two steps a zoom are taken off. The same idea keeps a small object round on a chart of the whole earth.

![Absolute in 64 bits, and relative in 32](figures/4-half-the-bits.png)

## 1. The two costs

An absolute number has to say *where* and *how different* in the same digits.

**Proposition 1.** In floating point with relative rounding $`u`$, real numbers near $`x`$ can be told apart only down to a spacing between $`u|x|`$ and $`2u|x|`$.

*Proof.* Between two powers of two, $`2^e \le |x| < 2^{e+1}`$, the numbers are evenly spaced by $`2u\cdot2^e`$. ∎

A point of the plane is two such numbers. *Check:* at width $`10^{-20}`$ the 129,600 pixels of the middle picture stand on 360 different points of the plane: one imaginary part for all of them, since it is close to 1, and one real part for each column, since it is close to 0. The first step $`z^2 + c`$ adds that real part to one near $`-1`$, and then it is lost too.

## 2. Differences

The Mandelbrot set asks whether $`z \to z^2 + c`$, started at 0, stays bounded. Choose one place $`C`$ with orbit $`Z_n`$, and write another as $`c = C + \delta`$, $`z_n = Z_n + d_n`$.

**Proposition 2.**

```math
d_{n+1} = 2 Z_n d_n + d_n^2 + \delta
```

exactly, and $`C`$ and $`c`$ do not appear.

*Proof.* Subtract $`Z_{n+1} = Z_n^2 + C`$ from $`z_{n+1} = (Z_n + d_n)^2 + C + \delta`$. ∎

**Why precision stops mattering.** While $`d`$ is small, all terms on the right are of its own size at most. Floating point rounds each *relative to itself*, so one step adds an error of a few $`u`$ times the terms, however small they are. In absolute form the error is $`u`$ times $`|Z_n|`$, however small the difference is. To first order, zooming in by any factor scales $`\delta`$, $`d`$ and the rounding error together. The same argument works for any polynomial step: expand it round the reference, and the constant term cancels.

The reference orbit itself must be right. We take $`C = i`$, whose orbit is $`i,\ -1+i,\ -i,\ -1+i,\ \dots`$: whole numbers, for ever. In general it is computed once, with as many digits as the depth needs.

**One precaution.** When $`Z_n + d_n`$ comes out smaller than $`d_n`$, the difference has lost its meaning. The remedy, known as rebasing, is to take $`Z_n + d_n`$ as the new difference from the start of the orbit. $`Z_0 = 0`$, so this too is exact.

## 3. The view that stays

![The same view at four depths](figures/4-same-view.png)

The point $`i`$ falls into a loop of two, $`-1+i \to -i`$. Going once round it multiplies a small difference by $`\mu = 2(-1+i)\cdot 2(-i) = 4 + 4i`$. So magnify $`|\mu| = 5.66`$ times and turn by 45 degrees, and to first order every point needs just two steps more. That the set looks more and more like itself under this zoom, at every point whose orbit ends in a loop in this way, is a theorem of Tan Lei. [1] has a short proof.

*Check.* We compared counts at 129,600 pixels, less two for each zoom. The views after 22, 66 and 169 zooms (widths $`6\cdot10^{-17}`$, $`4\cdot10^{-50}`$ and $`10^{-127}`$, with 64-bit differences) were identical at **every pixel**. The first, at width 0.002, agreed at 96.75 percent, since the square $`d^2`$ still matters there.

## 4. Against many digits

Counts at 21 x 21 points, compared with fixed-point arithmetic of up to 280 bits:

| Width | Absolute, 64-bit | Relative, 64-bit | **Relative, 32-bit** |
|---|---|---|---|
| $`10^{-8}`$ | 100% right | 100% | 100% |
| $`10^{-14}`$ | 89% | 100% | 100% |
| $`10^{-20}`$ | **0%** | 100% | **100%** |
| $`10^{-30}`$ | 0% | 100% | **100%** |

## 5. The same thing on a chart

![A ring 1.5 metres across, in 32-bit numbers](figures/4-ring.png)

A ring 1.5 metres across on a quay, in 32-bit metres. Measured from the middle of the earth, the numbers can only step by half a metre there, and the ring is a box. Measured from the quay, the error is 0.00000003 metres. Same bits, same ring. Map and game engines know this as "camera-relative" drawing.

## 6. What depth does cost

**The address.** To say where a view of width $`w`$ is in the plane takes, for a typical place, about $`2\log_2(1/w)`$ bits: 133 at $`10^{-20}`$ and 850 at $`10^{-128}`$. No way of writing escapes it, because there are that many places to be. (A few places, like our $`i`$, have short names at any depth.) What we escape is carrying those bits in every pixel. They are paid once.

## 7. Using it

**On a chart or in a viewer.** Keep the reference of each tile in 64 bits, and offsets from it in 32. **Subtract in 64 bits, before converting.** If the reference itself goes to 32 bits, the error is back: a tester got 8 to 30 nanometres where 1 was allowed. An offset below $`2^k`$ is wrong by at most $`2^{k-25}`$:

| Error allowed | Offsets must stay below |
|---|---|
| 1 nm | 31.25 mm |
| 1 µm | 32 m |
| 1 mm | 32.8 km |
| 1 cm | 262 km |

**In a deep zoom.** With `m` the place in the orbit and `d` the difference:

```
d = 2*Z[m]*d + d*d + d0;  m = m + 1
z = Z[m] + d                     # test this for escape
if |z| < |d|:  d = z;  m = 0     # rebasing: Z[0] = 0
```

*How many digits for the reference?* Enough to tell its neighbours apart: about $`\log_2(1/w)`$ bits for each coordinate at width $`w`$, and some ten more. Our $`i`$ needs none of this. *Does rebasing matter?* Here hardly: it changed fewer than one pixel in a thousand, since this orbit stays away from zero. For references that come near zero it does. Stop following points that have escaped, or they overflow.

## 8. Limits

- The reference must be near. Far from it differences are not small and nothing is gained.
- 32-bit numbers end near $`10^{-38}`$ in *size*, so deeper views need a separate exponent or 64 bits. Below about $`10^{-300}`$, so do 64-bit numbers.
- The unchanging view belongs to special points. Elsewhere the *arithmetic* gets no harder with depth, but the picture changes and counts grow.
- We argued for one step. Errors also grow along the orbit, as differences do. The table is evidence that this did no harm here, not a proof that it never can.

## 9. What was known

All of it, in parts. Perturbation is how deep-zoom programs have worked for years [2].

## References

1. D. Calegari, *Surgery sequences and self-similarity of the Mandelbrot set*, [arXiv:2202.09832](https://arxiv.org/abs/2202.09832).
2. *Mathematical background* of [Fractalshades](https://gbillotey.github.io/Fractalshades-doc/math.html), which credits the idea to K. I. Martin.
