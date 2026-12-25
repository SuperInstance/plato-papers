# The Best Push

**How often should the best manoeuvre reverse?**

*Paper 8 in [the series](README.md), following [paper 7](7-it-must-show.md). 2026-12-24. Every number is printed by [`experiments/p8_best_push.py`](experiments/p8_best_push.py).*

**Abstract.** A push tells us the distance of another boat by the part of it that the other's own motion could not have imitated. Which push, within the limits of the engine, leaves the most? We find a pattern: if the unknown motion can imitate polynomials of degree $`m`$, and we control the $`k`$-th derivative of our position, the best manoeuvre is always at full strength and reverses $`m + 1 - k`$ times. We prove that it reverses at least that often, and that the count is exact when $`k = m+1`$ and in the smallest case with a reversal. For the rest it is a conjecture. It held in all 21 cases we computed. For boats it means: if the bearing stands still, push across and hold. **If it moves, push across and reverse half way.**

![Three limits, three best manoeuvres](figures/8-best-push.png)

## 1. The problem

By paper 7, what a small push teaches is the size of what is left of our shift across the line of sight, $`a(t)`$, once the best imitation is taken away. (If the distance changes little, dividing by it is only a constant.) So let $`P_m`$ remove the best polynomial of degree $`m`$ in the mean-square sense on $`[0, T]`$. The problem is

```math
\text{maximize } \|P_m a\| \quad\text{with}\quad |a^{(k)}(t)| \le A .
```

- $`k = 2`$: the engine limits the push. $`k = 1`$: a light boat that turns at once, but has a top speed.
- $`m = 1`$: the unknown is a straight line in time. $`m = 2`$: an unknown steady acceleration as well.

**How large is $`m`$ for a boat that is really steady?** One would say 1. This is the surprise:

**Proposition 1.** Let the other be steady, $`p = r_0 + tw`$, seen in the plane, and measure the turning of the bearing times $`|p|^2`$. The changes of $`p`$ that keep the starting distance produce *all polynomials of degree 2*, if the bearing moves ($`r_0 \times w \neq 0`$). If it stands still, they produce $`|p|`$ times the polynomials of degree 1.

*Proof.* A change $`\delta`$ turns the bearing by $`\delta \times p/|p|^2`$, up to sign. Let $`e`$ point along $`r_0`$ and $`f`$ across it. The changes are combinations of $`f`$, $`tf`$ and $`te`$. Crossed with $`r_0 + tw`$ they give $`f\times r_0 + t\,f\times w`$, then $`t`$ times that, and $`t^2\,e\times w`$. If $`e \times w \ne 0`$, these three span all quadratics, since $`f \times r_0 \neq 0`$. If $`e \times w = 0`$, the third is zero, and $`p = r_0(1 + \kappa t)`$ makes the others $`(1+\kappa t)`$ times a constant and $`t`$. ∎

So **a moving bearing raises $`m`$ from 1 to 2, however slowly it moves.** What does it is the closing speed. If it is wrong by $`\Delta v`$ while the bearing turns at the rate $`\dot\beta`$, the bearing bends as if we had been pushed sideways by $`2\,\Delta v\,\dot\beta`$, the Coriolis term.

## 2. What can be proved

Write $`u = a^{(k)}/A`$, and $`K`$ for the operator with $`\|P_m a\|^2 = A^2\langle u, Ku\rangle`$.

**Lemma 2.** Let $`k \le m+1`$, $`w = P_m a`$ and $`\psi = Ku`$. Then $`w = (-1)^k\psi^{(k)}`$. At both ends $`\psi`$ and its first $`k-1`$ derivatives are zero. And $`\psi`$ is orthogonal to all polynomials of degree $`m - k`$.

*Proof.* $`Ku`$ is the adjoint of $`k`$-fold integration applied to $`w`$, that is, $`w`$ integrated $`k`$ times from the end. It vanishes at the end with $`k-1`$ derivatives by construction, and at the start because $`w`$ is orthogonal to polynomials of degree $`k-1 \le m`$. For a polynomial $`q`$ of degree $`m-k`$, integrating by parts $`k`$ times gives $`\langle\psi, q\rangle = \langle w, Q\rangle`$ with $`Q^{(k)} = q`$. $`Q`$ has degree $`m`$, so this is zero. ∎

**Theorem 3.** Let $`1 \le k \le m`$. A best control is $`u = \pm1`$ almost everywhere, with $`u = \operatorname{sign}\psi`$, and it reverses at least $`m + 1 - k`$ times.

*Proof.* $`\langle u, Ku\rangle`$ is convex, so the maximum over $`|u| \le 1`$ is reached with $`|u| = 1`$, and any maximum satisfies $`\langle\psi, v - u\rangle \le 0`$ for all allowed $`v`$: hence $`u = \operatorname{sign}\psi`$ wherever $`\psi \neq 0`$. Suppose first that $`\psi \neq 0`$ almost everywhere. A continuous function orthogonal to all polynomials of degree $`m-k`$ changes sign at least $`m-k+1`$ times: otherwise a polynomial of that degree with the same signs would give a non-zero product. So $`u`$ does too. If $`\psi`$ vanished on a set of positive measure, so would $`\psi^{(2k)} = \pm(u - q)`$ almost everywhere on it, with $`q`$ a polynomial of degree $`m-k`$. Then $`q`$ would equal $`1`$ or $`-1`$ on a set of positive measure, and so everywhere, and $`u - q`$ would never change sign. A function with $`2k`$ zeros at the ends whose $`2k`$-th derivative has one sign has one sign itself, or is zero. Being orthogonal to constants, $`\psi`$ would be zero, and so would the maximum. ∎

**Theorem 4** *(hold)*. If $`k = m+1`$, the best control is $`u = 1`$ throughout (or $`-1`$).

*Proof.* Now $`\psi`$ solves $`(-1)^k\psi^{(2k)} = u`$ with $`k`$ zeros at each end. The kernel of $`K`$ is the Green's function of this problem. For $`k = 2`$ it is the shape of a bar clamped at both ends under a point load,

```math
K(s, x) = \tfrac16\, s^2(1-x)^2\,\bigl(3x(1-s) - s(1-x)\bigr), \qquad s \le x,\ T = 1,
```

and it is positive: a clamped bar pushed at one point bends the same way everywhere. For general $`k`$ it is positive as well (Boggio's formula in one dimension [1]). With a positive kernel, $`\langle u, Ku\rangle \le \langle |u|, K|u|\rangle \le \langle 1, K1\rangle`$. ∎

**Theorem 5** *(one tack)*. If $`m = k = 1`$, the best control reverses exactly once, half way.

*Proof.* By Lemma 2, $`-\psi'' = u - q`$ with $`q`$ a constant, $`\psi = 0`$ at both ends, $`\int\psi = 0`$ and $`u = \operatorname{sign}\psi`$. Between zeros, $`\psi`$ is a parabola, with curvature $`1 - q`$ where it is positive and $`1 + q`$ where it is negative. The slopes agree at the zeros, so all have the same size $`g`$ there, and the pieces have lengths $`2g/(1 \mp q)`$ and areas proportional to $`g^3/(1 \mp q)^2`$. Let there be $`n_+`$ and $`n_-`$ pieces. Equal areas require $`(1-q)/(1+q) = \sqrt{n_+/n_-}`$, and then the lengths add up to 1 when $`g = (\sqrt{n_+} + \sqrt{n_-})^{-2}`$. On each piece $`w = \pm\psi'`$ runs evenly from $`g`$ to $`-g`$, so $`\|w\| = g/\sqrt3`$. That is largest for the fewest pieces, $`n_+ = n_- = 1`$, for which $`q = 0`$ and both have the same length. ∎

**The size of what is left**, as a root mean square: hold with $`k = 2`$, $`m = 1`$: $`AT^2/\sqrt{720}`$. One tack with $`k = 1`$, $`m = 1`$: $`AT/\sqrt{48}`$. Generally for $`k = m+1 = n`$: $`A\,T^n\,n!/\bigl((2n)!\sqrt{2n+1}\bigr)`$.

**With a limit on effort in place of strength** ($`k = 2`$, $`m = 1`$):

- *Fuel*, $`\int|a''|`$ limited: one short burst exactly half way. For $`\langle u, Ku\rangle \le \max K\,(\int|u|)^2`$, and the largest value of a positive semidefinite kernel lies on its diagonal, $`K(x,x) = x^3(1-x)^3/3`$, greatest in the middle: $`1/192`$.
- *Energy*, $`\int a''^2`$ limited: the largest eigenfunction of $`K`$. This is the *lowest note of a bar clamped at both ends*. Our computed wavenumber is 4.730, the textbook's 4.7300. Holding a constant push of the same energy leaves 83 percent as much.

## 3. The conjecture

> **For $`1 \le k \le m+1`$ the best control reverses exactly $`m+1-k`$ times.**

We cut $`[0, T]`$ into 1,200 steps and climbed from 300 random starts in each case. Each step of the climb, $`u \to \operatorname{sign}(Ku)`$, can only improve. The best control found, with the places where it reverses:

| | $`k=1`$ | $`k=2`$ | $`k=3`$ | $`k=4`$ | $`k=5`$ | $`k=6`$ |
|---|---|---|---|---|---|---|
| $`m=0`$ | **0** | | | | | |
| $`m=1`$ | **1**: .500 | **0** | | | | |
| $`m=2`$ | 2: .292 .707 | 1: .500 | **0** | | | |
| $`m=3`$ | 3: .192 .500 .808 | 2: .319 .681 | 1: .500 | **0** | | |
| $`m=4`$ | 4 | 3: .222 .500 .778 | 2: .338 .662 | 1: .500 | **0** | |
| $`m=5`$ | 5 | 4 | 3 | 2: .352 .648 | 1: .500 | **0** |

Bold is proved. **All 21 cases agree.** More than that: of 6,300 climbs, all but 7 ended at that same number of reversals. There seem to be no other peaks to get stuck on. (At $`m = 6`$ and $`k \ge 6`$ our numbers drown in rounding, and we leave it out.)

A way to say it: *one reversal for every way the unknown can bend that your engine cannot out-bend.*

Functions whose top derivative is $`\pm1`$ with a few reversals are the "perfect splines" of approximation theory, and problems of this kind have been studied there since the 1960s [2]. An expert may recognize the conjecture as known, or prove it in a page. We would like to hear.

## 4. At sea

**Bearing still.** Then $`m = 1`$, provided the time to contact is known, as it is from apparent size (paper 5). Push across and hold.

**Bearing moving.** Then $`m = 2`$. We let the computer search all gentle pushes in any direction, with the exact geometry:

| The bearing sweeps in 60 s | Best number of reversals | At | Holding across | Reversing half way |
|---|---|---|---|---|
| 0° | 0 | | 100% | 37% |
| 0.01° | 1 | .50 | **0%** | 100% |
| 10° | 1 | .50 | **0%** | 98% |
| 30° | 1 | .49 | **0%** | 89% |
| 60° | 1 | .43 | **0%** | 56% |

The last two columns say how much is learned, compared with the best. Here the other crosses ahead, and we push along its own track. That is why holding gives exactly nothing: it is the blind thrust of paper 5 for a weak engine.

The jump from 0 to 0.01 degrees looks absurd, and it is: it supposes that the other's closing speed might be *anything*, thousands of metres a second. If the speed is known within limits, holding slowly comes back. With 10 degrees of sweep, a push of 0.05 m/s² and 0.2 degrees of noise:

| Closing speed known to | Holding: distance to | Reversing: distance to | $`2\,\Delta v\,\dot\beta/A`$ |
|---|---|---|---|
| 0.3 m/s | **8%** | 19% | 3% |
| 1 m/s | **14%** | 19% | 12% |
| 3 m/s | 36% | **19%** | 35% |
| 10 m/s | 118% | **19%** | 116% |

**The rule.** Reverse half way, unless $`2 \times`$ (what you do not know of its closing speed) $`\times`$ (bearing rate) is small against your push. Holding can never do better than that ratio. Reversing does not care.

**How long?** For holding, with noise $`\sigma`$, distance $`R`$ and $`n`$ looks a second, the relative error falls to $`p`$ after $`T = \bigl(\sigma R\sqrt{720}/(A\,p\sqrt n)\bigr)^{2/5}`$. At 1,750 metres with 0.05 m/s², 0.2 degrees and two looks a second, 10 percent takes 56 seconds, and 3 percent takes 90. Because of the power 2/5, reversing takes only 1.48 times as long as holding would for the same precision.

## 5. Where it stops being true

The theory is for pushes that are small against the distance. We compared with the best of twelve searches over twenty free pushes, at three encounters 800 to 1,750 metres off:

| Push moves us by | Best found, error against reversing half way |
|---|---|
| 36 m | 94%, 96%, 88% |
| 180 m | 42%, 94%, 34% |
| 540 m | 51%, 35%, 34% |

For gentle pushes the simple rule is within 12 percent of the best. For strong ones, two or three times more can be had, by moving so that the geometry itself changes, usually closer. Finding those paths is a well-studied problem [3], and our rule is no substitute.

## 6. What was known

That the best manoeuvres at long range are at full strength and switch between extremes is in [4], for other limits and another measure of precision. [3] solves for the paths of an observer at constant speed. We did not find the count $`m + 1 - k`$, the clamped bar, or the change from hold to reverse when the bearing moves. As before, that reports our search and claims no priority.

## 7. Limits

- Theorem 3 gives a lower count only. The upper one is numerical.
- Section 1 treats the distance as constant, except where section 4 says that it uses the exact geometry.
- Noise is taken as equal and independent at every look. Waves are not like that.
- Simulated throughout. **This is not a lookout, and nothing here should steer a boat.**

## References

1. T. Boggio, *Sulle funzioni di Green d'ordine m*, Rend. Circ. Mat. Palermo 20, 1905.
2. S. Karlin, *Some variational problems on certain Sobolev spaces and perfect splines*, Bull. Amer. Math. Soc. 79, 1973.
3. J.-M. Passerieux and D. Van Cappel, *Optimal observer maneuver for bearings-only tracking*, IEEE Trans. Aerospace and Electronic Systems 34(3), 1998, [doi:10.1109/7.705885](https://doi.org/10.1109/7.705885).
4. *Optimizing the receiver maneuvers for bearings-only tracking*, Automatica, 1999, [S0005109898001836](https://www.sciencedirect.com/science/article/abs/pii/S0005109898001836).
