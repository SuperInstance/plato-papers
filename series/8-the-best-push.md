# The Best Push

**How often should the best manoeuvre reverse?**

*Paper 8 in [the series](README.md), following [paper 7](7-it-must-show.md). 2026-12-24. Every number is printed by [`experiments/p8_best_push.py`](experiments/p8_best_push.py).*

**Abstract.** A push tells us the distance of another boat by the part of it that the other's own motion could not have imitated. Which push, within the limits of the engine, leaves the most? We find a pattern: if the unknown motion can imitate polynomials of degree $`m`$, and we control the $`k`$-th derivative of our position, the best manoeuvre is always at full strength and reverses $`m + 1 - k`$ times. We prove that it reverses at least that often, and that the count is exact when $`k = m+1`$ and when $`k = m`$. The second proof was found by the AI agent that refereed this paper. For $`k < m`$ it is a conjecture, which survived every test we made. For boats with a limited engine it means: if the bearing stands still, push across and hold. **If it moves, reverse half way.** The same rule calibrates a satellite's thruster.

![Three limits, three best manoeuvres](figures/8-best-push.png)

## 1. The problem

By paper 7, what a small push teaches is the size of what is left of our shift across the line of sight, $`a(t)`$, once the best imitation is taken away. (If the distance changes little, dividing by it is only a constant.) So let $`P_m`$ remove the best polynomial of degree $`m`$ in the mean-square sense on $`[0, T]`$, and let $`\|f\|`$ be the root mean square of $`f`$ over $`[0, T]`$. The problem is

```math
\text{maximize } \|P_m a\| \quad\text{with}\quad |a^{(k)}(t)| \le A .
```

- $`k = 2`$: the engine limits the push. $`k = 1`$: a light boat that turns at once, but has a top speed across, or may not swing its heading by more than some angle.
- $`m = 1`$: the unknown is a straight line in time. $`m = 2`$: an unknown steady acceleration as well.

**How large is $`m`$ for a boat that is really steady?** One would say 1. This is the surprise:

**Proposition 1.** Let the other be steady, $`p = r_0 + tw`$, seen in the plane, and measure the turning of the bearing times $`|p|^2`$. The changes of $`p`$ that keep the starting distance produce *all polynomials of degree 2*, if the bearing moves ($`r_0 \times w \neq 0`$). If it stands still, they produce $`|p|`$ times the polynomials of degree 1.

*Proof.* A change $`\delta`$ turns the bearing by $`\delta \times p/|p|^2`$, up to sign. Let $`e`$ point along $`r_0`$ and $`f`$ across it. The changes are combinations of $`f`$, $`tf`$ and $`te`$. Crossed with $`r_0 + tw`$ they give $`f\times r_0 + t\,f\times w`$, then $`t`$ times that, and $`t^2\,e\times w`$. If $`e \times w \ne 0`$, these three span all quadratics, since $`f \times r_0 \neq 0`$. If $`e \times w = 0`$, the third is zero, and $`p = r_0(1 + \kappa t)`$ makes the others $`(1+\kappa t)`$ times a constant and $`t`$. ∎

So **a moving bearing raises $`m`$ from 1 to 2, however slowly it moves.** What does it is the closing speed. If it is wrong by $`\Delta v`$ while the bearing turns at the rate $`\dot\beta`$, the bearing bends as if we had been pushed sideways by $`2\,\Delta v\,\dot\beta`$, the Coriolis term.

## 2. What can be proved

Take $`A = T = 1`$, write $`u = a^{(k)}`$, and $`K`$ for the operator with $`\|P_m a\|^2 = \langle u, Ku\rangle`$. The best shape does not depend on $`A`$.

**Lemma 2.** Let $`k \le m+1`$, $`w = P_m a`$ and $`\psi = Ku`$. Then $`w = (-1)^k\psi^{(k)}`$. At both ends $`\psi`$ and its first $`k-1`$ derivatives are zero. And $`\psi`$ is orthogonal to all polynomials of degree $`m - k`$.

*Proof.* $`Ku`$ is the adjoint of $`k`$-fold integration applied to $`w`$, that is, $`w`$ integrated $`k`$ times from the end. It vanishes at the end with $`k-1`$ derivatives by construction, and at the start because $`w`$ is orthogonal to polynomials of degree $`k-1 \le m`$. For a polynomial $`q`$ of degree $`m-k`$, integrating by parts $`k`$ times gives $`\langle\psi, q\rangle = \langle w, Q\rangle`$ with $`Q^{(k)} = q`$. $`Q`$ has degree $`m`$, so this is zero. ∎

**Theorem 3.** Let $`1 \le k \le m`$. A best control is $`u = \pm1`$ almost everywhere, with $`u = \operatorname{sign}\psi`$, and it reverses at least $`m + 1 - k`$ times.

*Proof.* $`\langle u, Ku\rangle`$ is convex, so the maximum over $`|u| \le 1`$ is reached with $`|u| = 1`$, and any maximum satisfies $`\langle\psi, v - u\rangle \le 0`$ for all allowed $`v`$: hence $`u = \operatorname{sign}\psi`$ wherever $`\psi \neq 0`$. Suppose first that $`\psi \neq 0`$ almost everywhere. A continuous function orthogonal to all polynomials of degree $`m-k`$ changes sign at least $`m-k+1`$ times: otherwise a polynomial of that degree with the same signs would give a non-zero product. So $`u`$ does too. If $`\psi`$ vanished on a set of positive measure, so would $`\psi^{(2k)} = \pm(u - q)`$ almost everywhere on it, with $`q`$ a polynomial of degree $`m-k`$. Then $`q`$ would equal $`1`$ or $`-1`$ on a set of positive measure, and so everywhere, and $`u - q`$ would never change sign. A function with $`2k`$ zeros at the ends whose $`2k`$-th derivative has one sign has one sign itself, or is zero. Being orthogonal to constants, $`\psi`$ would be zero, and so would the maximum. (That *every* best control has $`|u| = 1`$: if not, there is a small $`h`$ on part of the set where $`|u| < 1`$ with $`u \pm h`$ both allowed. Then $`h`$ must leave nothing, so it is a polynomial that vanishes on a set of positive measure, and $`h = 0`$.) ∎

**Theorem 4** *(hold)*. If $`k = m+1`$, the best control is $`u = 1`$ throughout (or $`-1`$).

*Proof.* Now $`\psi`$ solves $`(-1)^k\psi^{(2k)} = u`$ with $`k`$ zeros at each end. The kernel of $`K`$ is the Green's function of this problem. For $`k = 2`$ it is the shape of a bar clamped at both ends under a point load,

```math
K(s, x) = \tfrac16\, s^2(1-x)^2\,\bigl(3x(1-s) - s(1-x)\bigr), \qquad s \le x,\ T = 1,
```

and it is positive: a clamped bar pushed at one point bends the same way everywhere. For general $`k`$ it is proportional to $`\int_{|x-s|}^{x+s-2xs}\bigl(y^2 - (x-s)^2\bigr)^{k-1}dy`$ (Boggio [1], in one dimension), which is positive. With a positive kernel, $`\langle u, Ku\rangle \le \langle |u|, K|u|\rangle \le \langle 1, K1\rangle`$. ∎

**Theorem 5** *(one tack)*. If $`m = k = 1`$, the best control reverses exactly once, half way. (This case is known, as an inequality of Dacorogna, Gangbo and Subía [5].)

*Proof.* By Lemma 2, $`-\psi'' = u - q`$ with $`q`$ a constant, $`\psi = 0`$ at both ends, $`\int\psi = 0`$ and $`u = \operatorname{sign}\psi`$. Between zeros, $`\psi`$ is a parabola, with curvature $`1 - q`$ where it is positive and $`1 + q`$ where it is negative. No slope at a zero can be zero, for then that parabola would not come back. The slopes agree at the zeros, so all have the same size $`g`$ there, and the pieces have lengths $`2g/(1 \mp q)`$ and areas proportional to $`g^3/(1 \mp q)^2`$. Let there be $`n_+`$ and $`n_-`$ pieces. Equal areas require $`(1-q)/(1+q) = \sqrt{n_+/n_-}`$, and then the lengths add up to 1 when $`g = (\sqrt{n_+} + \sqrt{n_-})^{-2}`$. On each piece $`w = \pm\psi'`$ runs evenly from $`g`$ to $`-g`$, so $`\|w\| = g/\sqrt3`$. That is largest for the fewest pieces. $`\int\psi = 0`$ needs both signs, so these are $`n_+ = n_- = 1`$, for which $`q = 0`$ and both have the same length. ∎

**Theorem 6** *(reverse half way)*. If $`m = k`$, for every $`k \ge 1`$, the best control reverses exactly once, half way.

For $`k = 2`$ this is the boat with a limited engine and a moving bearing.

*Proof.* By Theorem 3 there are $`N \ge 1`$ reversals. We show $`N = 1`$ by finding, for $`N \ge 2`$, a small shift of the reversals that does better.

*(a) The equation.* $`(-1)^k\psi^{(2k)} = u - q`$ with $`q`$ now a constant, $`u = \operatorname{sign}\psi`$, and $`k`$ zeros of $`\psi`$ at each end. As in Theorem 3, $`|q| < 1`$. Multiply by $`t\psi'`$ and integrate by parts. With $`\int\psi = 0`$ and $`\int|\psi| = \langle u, Ku\rangle = \|w\|^2`$ this gives $`w(1)^2 = (2k+1)\|w\|^2`$, and from the other end the same for $`w(0)^2`$. So $`w`$ is not zero at the ends. The equation does not contain $`t`$, so it has a conserved energy, which at the ends is $`\tfrac12w^2 > 0`$. If zeros of $`\psi`$ piled up somewhere, $`\psi`$ and $`2k-1`$ derivatives would vanish there, and with them the energy. So there are finitely many. Counting by Rolle's theorem: $`2k`$ zeros at the ends and $`Z`$ inside force $`Z`$ sign changes in $`\psi^{(2k)}`$, which has $`N`$. So all zeros are simple, at the reversals $`\tau_1 < \dots < \tau_N`$.

*(b) Shifting.* Let $`\sigma_i = \pm1`$ be the sign of $`\psi'(\tau_i)`$. They alternate. Moving $`\tau_i`$ by $`\sigma_i b_i`$ changes $`\langle u, Ku\rangle`$, to second order, by

```math
4\sum_{i,j} b_i b_j K(\tau_i, \tau_j) - 2\sum_i b_i^2\,|\psi'(\tau_i)| .
```

Here $`K(s,x) = G(s,x) - G_1(s)G_1(x)/\int G_1`$, where $`G`$ is the positive kernel of Theorem 4 for the same $`k`$ and $`G_1 = \int G(\cdot, x)\,dx`$. If $`N \ge 2`$ there is $`b \ne 0`$ with $`\sum b_iG_1(\tau_i) = 0`$, and for it $`K`$ may be replaced by $`G`$. So it is enough to show that the matrix $`2G(\tau_i,\tau_j) - |\psi'(\tau_i)|\,\delta_{ij}`$ is positive definite.

*(c) It is.* Put $`\rho_i = 2/|\psi'(\tau_i)|`$. We need the smallest eigenvalue $`\lambda`$ of the matrix $`G(\tau_i,\tau_j)\rho_j`$ to be more than 1. The kernel $`G`$ is an oscillation kernel [6], so the left eigenvector $`\ell`$ of $`\lambda`$ alternates in sign, and we may take $`\operatorname{sign}\ell_i = \sigma_i`$. Then $`L = \sum\ell_iG(\cdot,\tau_i)`$ equals $`\lambda\ell_j/\rho_j`$ at $`\tau_j`$, and changes sign $`N-1`$ times and no more.

Differentiate the equation: $`f = \psi'`$ satisfies $`(-1)^kf^{(2k)} = 2\sum\sigma_i\delta_{\tau_i} = \sum\rho_if(\tau_i)\delta_{\tau_i}`$, *because $`q' = 0`$*. Hence $`f = \sum G(\cdot,\tau_i)\rho_if(\tau_i) + z`$, where $`z`$ is a polynomial of degree below $`2k`$ that takes care of the ends: its derivatives there are zero up to the order $`k-2`$, and $`z^{(k-1)} = \psi^{(k)}`$. Multiply by $`\ell_i`$, add up, and use Green's identity for the last term:

```math
(1-\lambda)\sum|\ell_i f(\tau_i)| = \sum\ell_iz(\tau_i) = \psi^{(k)}(0)L^{(k)}(0) - \psi^{(k)}(1)L^{(k)}(1).
```

Just after 0, $`\psi`$ has the sign $`-\sigma_1`$ and $`L`$ the sign $`\sigma_1`$. Just before 1, both have the sign $`\sigma_N`$. So the first product is negative and the second positive. (Neither is zero: $`\psi^{(k)} = \pm w`$ by (a), and one more zero of $`L`$ at an end would be one too many.) The right side is negative, and $`\lambda > 1`$.

*(d) Where.* With one reversal, at $`\tau`$, (a) and the signs of $`\psi`$ at the ends give $`w(1) = (-1)^{k+1}w(0)`$. The difference of the two sides is a polynomial in $`\tau`$ of degree at most $`2k+1`$, odd about $`\tfrac12`$, with zeros of order $`k`$ at 0 and at 1. That leaves only a multiple of $`\tau^k(1-\tau)^k(2\tau-1)`$, and $`\tau = \tfrac12`$. ∎

*Check.* [`p8_proof.py`](experiments/p8_proof.py) works out (d) in symbols for $`k`$ up to 5, and tests (a) and (b): for $`k \le 3`$, a balanced control with $`n = 2, 3, 4`$ reversals can be bettered in exactly $`n-1`$ independent ways.

*Why it stops at $`m = k`$.* For $`m > k`$, $`q`$ is no longer constant, and (c) gains the term $`-\int Lq'`$. If one could show $`\lambda > 1`$ all the same, the conjecture below would follow, since there would be $`m+1-k`$ conditions on $`b`$ in place of one. In every case computed it was so.

**The size of what is left**, as a root mean square: hold with $`k = 2`$, $`m = 1`$: $`AT^2/\sqrt{720}`$. One tack with $`k = 1`$, $`m = 1`$: $`AT/\sqrt{48}`$. Generally for $`k = m+1 = n`$: $`A\,T^n\,n!/\bigl((2n)!\sqrt{2n+1}\bigr)`$.

**With a limit on effort in place of strength** ($`k = 2`$, $`m = 1`$):

- *Fuel*, $`\int|a''|`$ limited: a burst centred half way, the shorter and stronger the better. For $`\langle u, Ku\rangle \le \max K\,(\int|u|)^2`$, and the largest value of a positive semidefinite kernel lies on its diagonal, $`K(x,x) = x^3(1-x)^3/3`$, greatest in the middle: $`1/192`$. A burst that lasts a tenth of the time reaches 99 percent of this limit, one that lasts half the time 83.
- *Energy*, $`\int a''^2`$ limited: the largest eigenfunction of $`K`$. This is the *lowest note of a bar clamped at both ends*. Our computed wavenumber is 4.730, the textbook's 4.7300. Holding a constant push of the same energy leaves 83 percent as much.

## 3. The conjecture

> **For $`1 \le k \le m+1`$ the best control reverses exactly $`m+1-k`$ times.**

We cut $`[0, T]`$ into 1,200 steps and climbed from 300 random starts in each case. Each step of the climb, $`u \to \operatorname{sign}(Ku)`$, can only improve. The best control found, with the places where it reverses:

| | $`k=1`$ | $`k=2`$ | $`k=3`$ | $`k=4`$ | $`k=5`$ | $`k=6`$ |
|---|---|---|---|---|---|---|
| $`m=0`$ | **0** | | | | | |
| $`m=1`$ | **1**: .500 | **0** | | | | |
| $`m=2`$ | 2: .293 .707 | **1**: .500 | **0** | | | |
| $`m=3`$ | 3: .192 .500 .808 | 2: .319 .681 | **1**: .500 | **0** | | |
| $`m=4`$ | 4 | 3: .222 .500 .778 | 2: .338 .662 | **1**: .500 | **0** | |
| $`m=5`$ | 5 | 4 | 3 | 2: .352 .648 | **1**: .500 | **0** |

Bold is proved. **All 21 cases agree.** More than that: of 6,300 climbs, all but 7 ended at that same number of reversals. There seem to be no other peaks to get stuck on. 

Then we tried to break it without a grid ([`p8_knots.py`](experiments/p8_knots.py)): the moments of reversal are the unknowns, in 30-digit arithmetic, and each case is given one and two reversals *more* than the conjecture allows. If they were of any use, they would be used. In all cases up to $`m = 4`$, and for $`m = 5`$, $`k = 1`$, the extra ones moved to an end or onto each other, where they do nothing, and the result was the same to eight digits.

A way to say it: *one reversal for every way the unknown can bend that your engine cannot out-bend.*

Functions whose top derivative is $`\pm1`$ with a few reversals are the "perfect splines" of approximation theory [2]. In other words, our problem asks for the best constant in $`\|\varphi^{(m+1-k)}\|_{L^1} \le C\,\|\varphi^{(m+1)}\|_{L^2}`$ for functions with $`m+1`$ zeros at each end. Such inequalities have a large literature, surveyed in [7]. We did not find the count there, but an expert may recognize it. We would like to hear.

## 4. At sea

**Bearing still.** Then $`m = 1`$, provided the time to contact is known, as it is from apparent size (paper 5). Push across and hold.

**Bearing moving.** Then $`m = 2`$: with a limited engine, reverse half way. We let the computer search all gentle pushes in any direction, with the exact geometry:

| The bearing sweeps in 60 s | Best number of reversals | At | Holding, along the other's track | Reversing half way |
|---|---|---|---|---|
| 0° | 0 | | 100% | 37% |
| 0.01° | 1 | .50 | **0%** | 100% |
| 10° | 1 | .50 | **0%** | 98% |
| 30° | 1 | .49 | **0%** | 89% |
| 60° | 1 | .43 | **0%** | 56% |

The last two columns say how much is learned, compared with the best. The other crosses ahead here, so pushing across is pushing along its track, and that is the case in which holding gives exactly nothing: the blind thrust of paper 5 for a weak engine. In other directions holding does teach something, as the sweep grows. Three encounters at 1,500 metres, with 0.05 m/s² for 60 seconds, 0.2 degrees and nothing known of the other's speed:

| The other moves, m/s (across, ahead) | Holding across: distance to | Reversing half way |
|---|---|---|
| 8, −15 | 23% | **15%** |
| 15, −20 | 18% | 18% |
| −7, −9 | 44% | **16%** |

The jump from 0 to 0.01 degrees in the first table looks absurd, and it is: it supposes that the other's closing speed might be *anything*, thousands of metres a second. If the speed is known within limits, holding comes back. With 10 degrees of sweep, along the track, a push of 0.05 m/s² and 0.2 degrees of noise:

| Closing speed known to | Holding: distance to | Reversing: distance to | $`2\,\Delta v\,\dot\beta/A`$ |
|---|---|---|---|
| 0.3 m/s | **8%** | 19% | 3% |
| 1 m/s | **14%** | 19% | 12% |
| 3 m/s | 36% | **19%** | 35% |
| 10 m/s | 118% | **19%** | 116% |

**The rule.** Reverse half way, unless $`2 \times`$ (what you do not know of its closing speed) $`\times`$ (bearing rate) is small against your push. A push held along the other's track can never do better than that ratio. Reversing does not care. For large sweeps, above some 30 degrees, compute both.

**If your heading is what is limited** and not your engine, because the boat turns at once or because you do not want to be seen turning, then $`k = 1`$. Tack once, half way, if the bearing stands still. If it moves, tack twice, at 0.29 and 0.71 of the time.

**How long?** For holding, with noise $`\sigma`$, distance $`R`$ and $`\nu`$ looks a second, the relative error falls to $`p`$ after $`T = \bigl(\sigma R\sqrt{720}/(A\,p\sqrt\nu)\bigr)^{2/5}`$. At 1,750 metres with 0.05 m/s², 0.2 degrees and two looks a second, 10 percent takes 56 seconds, and 3 percent takes 90. Because of the power 2/5, reversing takes only 1.48 times as long as holding would for the same precision.

**If both are limited,** as in every real machine, we solved the problem by computer: a push of at most $`A`$, a speed across of at most $`V`$ (counted from the old course), $`m = 2`$, starting from no speed ([`p8_both.py`](experiments/p8_both.py)). What matters is $`V/(AT)`$, the share of the time that it takes to reach top speed:

| $`V/(AT)`$ | Reversing half way, cut off at top speed, against the best | The best changes direction at |
|---|---|---|
| 0.5 and more | 100% | the limit is never reached |
| 0.4 | 95% | .09 .90 |
| 0.3 | 82% | .17 .80 |
| 0.2 | 67% | .25 .73 |
| 0.1 | 46% | .30 .72 |
| 0.02 | 37% | .29 .70 |

It passes smoothly from one theorem's answer to the other's. *Rule:* up to $`T = 2V/A`$, reverse half way. For longer, set out one way, change direction at about 0.2 to 0.3 of the time, cross over, and change back at 0.7 to 0.8, always pushing as hard as you can until top speed. If you may *begin* with a speed across, begin at $`-AT/4`$: then reversing half way stays the best up to $`T = 4V/A`$.

*A robot.* A tester gave this to a floor robot with one camera, 0.5 degrees of noise, ten looks a second, 0.3 m/s² and at most 0.5 m/s across. A trolley moved 3 to 10 metres away. In six seconds, 89 percent of 300 distances came out within 10 percent. A plain sway like a sine gave 80, holding one push 45, and driving straight at the trolley 8. The code is in [`playtests/robot`](playtests/robot).

## 5. Using it: numbers for any trade

Whenever an unknown gain $`g`$ multiplies the effect of a known push, and an unknown polynomial of degree $`m`$ is added, this is the same problem. With $`n`$ readings of noise $`\sigma`$, evenly over $`T`$, the least relative error of the gain is

```math
\frac{\sigma}{\sqrt n\; g\,A\,T^k\, c}, \qquad c = \text{what is left for } A = T = 1 .
```

For $`k = 2`$ (a force is limited, a position is read):

| The unknown drift | Reverse at | $`c`$, best | $`c`$, hold | $`c`$, push the first half only |
|---|---|---|---|---|
| $`m=1`$: place and speed | never | 0.037268 | 0.037268 | 0.019901 |
| $`m=2`$: and a steady force | .5 | 0.013975 | **0** | 0.006988 |
| $`m=3`$: and one that grows evenly | .319, .681 | 0.007635 | **0** | 0.001165 |
| $`m=4`$ | .223, .500, .777 | 0.004902 | **0** | 0.001165 |
| $`m=5`$ | .165, .382, .618, .836 | 0.003446 | **0** | 0.000437 |

**A held push teaches nothing as soon as $`m \ge k`$**: a steady force cannot be told from a steady drift. Which sign comes first does not matter. For boats, $`g`$ is one over the distance and $`\sigma`$ is in radians, so the relative error of the distance is $`\sigma R/(\sqrt n\,A\,T^2c)`$, with $`n`$ the number of looks in all. A push that is held for a while and then stops is *not* a held push: it teaches, as the last column shows.

*A satellite.* A tester translated this to finding a satellite's mass, by firing a thruster of known force and watching the position. With 50 kg, 0.1 N, 600 seconds, a position each second and half a metre of noise, 500 simulated runs each:

| Drift | The best pattern: error of the mass | Fire steadily | Fire the first half | Formula |
|---|---|---|---|---|
| $`m=1`$ | **0.076%** | **0.076%** | 0.145% | 0.076% |
| $`m=2`$ | **0.19%** | impossible | 0.42% | 0.20% |
| $`m=3`$ | **0.37%** | impossible | 2.5% | 0.37% |

Up to seven times better than firing for half the time, from the same thruster. (The satellite burns fuel meanwhile. For long burns that must be put in, or it spoils a result this fine.) The code is in [`playtests/thruster`](playtests/thruster).

## 6. Where it stops being true

The theory is for pushes that are small against the distance. We compared with the best of twelve searches over twenty free pushes, at three encounters 800 to 1,750 metres off:

| Push moves us by | Best found, error against reversing half way |
|---|---|
| 36 m | 94%, 96%, 88% |
| 180 m | 42%, 94%, 34% |
| 540 m | 51%, 35%, 34% |

For gentle pushes the simple rule is within 12 percent of the best that twelve searches found. For strong ones, two or three times more can be had, by moving so that the geometry itself changes, usually closer. Finding those paths is a well-studied problem [3], and our rule is no substitute.

## 7. What was known

That the best manoeuvres at long range are at full strength and switch between extremes is in [4], for other limits and another measure of precision. [3] solves for the paths of an observer at constant speed. On the mathematical side, the case $`m = k = 1`$ is known [5], the case $`m = 0`$ goes back to E. Schmidt, and the general problem belongs to a well-studied family [7]. We did not find the count $`m + 1 - k`$, Theorem 6, or the change from hold to reverse when the bearing moves. That reports our search and claims no priority.

## 8. Limits

- For $`k < m`$, Theorem 3 gives a lower count only. The upper one is numerical.
- Theorem 6 was found and checked by AI agents and by computer. No human mathematician has read it yet.
- Section 1 treats the distance as constant, except where section 4 says that it uses the exact geometry.
- Noise is taken as equal and independent at every look. Waves are not like that.
- Simulated throughout. **This is not a lookout, and nothing here should steer a boat.**

## References

1. T. Boggio, *Sulle funzioni di Green d'ordine m*, Rend. Circ. Mat. Palermo 20, 1905.
2. S. Karlin, *Some variational problems on certain Sobolev spaces and perfect splines*, Bull. Amer. Math. Soc. 79, 1973.
3. J.-M. Passerieux and D. Van Cappel, *Optimal observer maneuver for bearings-only tracking*, IEEE Trans. Aerospace and Electronic Systems 34(3), 1998, [doi:10.1109/7.705885](https://doi.org/10.1109/7.705885).
4. S. Laurent-Michel and J.-P. Le Cadre, *Optimizing the receiver maneuvers for bearings-only tracking*, Automatica, 1999, [S0005109898001836](https://www.sciencedirect.com/science/article/abs/pii/S0005109898001836).
5. B. Dacorogna, W. Gangbo and N. Subía, *Sur une généralisation de l'inégalité de Wirtinger*, [Ann. Inst. H. Poincaré, Anal. Non Linéaire 9, 1992](https://numdam.org/item/AIHPC_1992__9_1_29_0/).
6. S. Karlin, *Total Positivity*, Stanford University Press, 1968; F. R. Gantmacher and M. G. Krein, *Oscillation Matrices and Kernels and Small Vibrations of Mechanical Systems*.
7. A. I. Nazarov and A. P. Shcheglova, *Steklov-type 1D inequalities (a survey)*, [arXiv:2101.10752](https://arxiv.org/abs/2101.10752).
