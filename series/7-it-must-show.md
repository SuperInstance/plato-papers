# It Must Show to Teach

**What a manoeuvre tells you is what it gives away**

*Paper 7 in [the series](README.md), following [paper 5](5-clock-and-thrust.md). 2026-12-24. Every number is printed by [`experiments/p7_show.py`](experiments/p7_show.py).*

**Abstract.** Two boats see only each other's direction. One holds a steady course. The other leaves its own, to find out how far away the first one is. We show that these are the same question: *does the manoeuvre tell me your distance?* and *can you see that I manoeuvred?* If the answer to one is no, so is the other. We describe all manoeuvres that teach nothing: they slide along the line of sight, as a hunting dragonfly does. And we prove a trade in the limit of small manoeuvres. With equal instruments, my relative error of the distance, times the number of sigmas by which you can be sure that I turned, tends to 1. For larger manoeuvres this is a rule of thumb and *not a guarantee*: chosen cleverly, they can teach several times more than they show.

![A wild weave that teaches nothing, and 1,500 manoeuvres on one line](figures/7-show.png)

## 1. Setting

As in paper 5, the relative position is $`r(t) = p(t) - a(t)`$. Here $`a`$ is our departure from a steady course, known to us. $`p`$ is where the other would be, seen from our steady course. We know only that $`p`$ belongs to a linear space $`V`$ of possible motions. For a steady other, $`V`$ is the straight lines $`\delta_0 + t\delta_1`$. For one with constant acceleration it would be the quadratics, and so on. We see the line along $`r(t)`$ at the times we look, and suppose $`r \neq 0`$.

## 2. The law

We look at a finite number of moments. In the plane, each look is one equation, and $`p`$ in the motions of degree $`m`$ has $`2(m+1)`$ unknowns. So fewer than $`2(m+1)`$ looks, 4 for a steady other, never suffice.

**Theorem 1.** The motion $`p`$ is *not* determined by what we see if and only if some $`\delta \in V`$, not zero throughout, lies along the line of sight at every look: $`\delta(t) \parallel r(t)`$.

*Proof.* If another $`p' \in V`$ gives the same directions, $`p' - a = \mu\,(p - a)`$ with $`\mu(t) > 0`$, then $`\delta = p' - p = (\mu - 1)\,r`$ is in $`V`$ and along $`r`$. Conversely, let $`\delta = \nu r`$. Over a finite number of looks $`\nu`$ is bounded, so for small $`\varepsilon`$ the motion $`p + \varepsilon\delta`$ is in $`V`$ and is seen in direction $`(1 + \varepsilon\nu)\,r`$, the same as before. ∎

In words: *a manoeuvre is wasted exactly when the lines of sight could have come from no manoeuvre at all.* (One exception for those who look only now and then: $`\delta`$ may be zero at one of the looks, and has no direction there. From here on we leave that out, by assuming either that no $`\delta`$ in question is zero at a look, or that both sides look all the time.)

For motions of a given degree this is, in other form, the condition of Fogel and Gavish [1]. The proof needs nothing about time, so $`t`$ may as well number looks from *several* boats: with $`a`$ the known place of each eye, a second boat takes the place of a push, unless the lines from both always fall together.

**Corollary 2** *(all wasted manoeuvres)*. They are $`a = p - \lambda\delta`$: choose any $`\delta \in V`$ and any factor $`\lambda(t) \ne 0`$ with $`\lambda\delta = p`$ at the start, and slide along the lines of sight of $`\delta`$.

There are very many, and they need not be gentle. The orange boat in the picture pushes with up to 1.6 m/s² and strays 254 metres from its steady course. It learns nothing. The blue one never exceeds 0.01 m/s², and learns.

Insects do this. In *motion camouflage* a dragonfly approaches along lines that make it look as if it stood still [2]. Corollary 2 is that strategy with a steady course in place of a fixed point, and seen from the other side: **camouflage hides the hunter's movement, and by the same act it hides the prey's distance from the hunter's eyes.**

*Check.* 1,000 random encounters each in two and three dimensions, with the other of degree 1 and 2. When we slid along the lines of sight, the measure of what is learned was below $`4\cdot10^{-16}`$ every time. With a sideways part added, it was above $`4\cdot10^{-7}`$ every time.

## 3. Two sides of one thing

The other boat holds its course. It sees us in the direction $`-r(t)`$.

**Corollary 3.** Let the other be steady. We can find its distance from bearings if and only if it can tell from bearings that we did not hold a steady course.

*Proof.* It cannot tell exactly when some steady relative motion $`\delta`$, a straight line in time, has the same lines of sight as $`r`$. By Theorem 1 that is when the distance is hidden from us. ∎

(If both look all the time, this holds for directions with their sense. With separate looks we count directions as lines.)

## 4. The trade

How *much* does it teach, and how much does it show? Let both sides look at the same moments, with independent errors of size $`\sigma`$ in the bearing. Let

- $`s`$ be the least possible error (Cramér–Rao) of the logarithm of the distance at the start, for us, who know nothing else of $`p`$, and
- $`d`$ be the least distance, in units of $`\sigma`$, between the bearings the other sees and those of *any* steady course. This is the number of sigmas by which it could tell, at best, if it knew what kind of turn to look for.

**Theorem 4.** In the plane, let there be at least 4 looks, let the bearing of $`p`$ move, and let $`a = \varepsilon b`$ with $`a = 0`$ at the start, not wasted. Then $`s\,d = 1 + O(\varepsilon)`$.

*Proof.* A small shift $`x(t)`$ of position turns the bearing by $`x_\perp/|r|`$, the part across the line of sight over the distance. Write $`V = \langle p\rangle \oplus V'`$, where $`V'`$ holds the straight lines whose first point does not change the distance at the start. Changing the logarithm of the starting distance means adding a multiple of $`p`$, up to $`V'`$. So $`1/s`$ is $`1/\sigma`$ times the distance of $`p_\perp/|r|`$ from the space $`\{\delta_\perp/|r| : \delta \in V'\}`$.

Let $`\delta^*`$ be the steady motion whose bearings $`\theta`$ away from ours are least in the mean-square sense, so $`\|\theta\| = \sigma d`$. Scaling changes no bearing, so take $`\delta^* = p + \eta`$ with $`\eta \in V'`$. Because the bearing of $`p`$ moves, only multiples of $`p`$ have its lines of sight, so as $`\varepsilon \to 0`$ the best $`\eta`$ is $`O(\varepsilon)`$. Now three things follow. In the first paragraph $`p`$ may be replaced by $`\delta^*`$, as they differ by an element of $`V'`$. The angle between $`\delta^*`$ and $`r`$ is $`\theta`$, so $`\delta^*_\perp/|r| = \theta\,(1 + O(\varepsilon))`$. And since $`\theta`$ is least, it is orthogonal to the turnings that $`V'`$ can make at $`\delta^*`$, which differ by $`O(\varepsilon)`$ from those at $`r`$. So the distance in the first paragraph is $`\|\theta\|\,(1 + O(\varepsilon))`$. ∎

*What tells us the scale is how far our push has moved the view beyond what a steady course could do.*

*Check.* 300 random encounters at each size:

| Push moves us by | $`s \cdot d`$: 5% of cases below | median | 95% below |
|---|---|---|---|
| 0.1% of the distance | 0.992 | **1.000** | 1.012 |
| 1% | 0.943 | **1.001** | 1.111 |
| 3% | 0.691 | **0.996** | 1.250 |
| 10% | 0.594 | 1.052 | 1.752 |
| 30% | 0.573 | 1.167 | 2.632 |

So it is exact in the limit. "Small" means small against the distance *and* against the sweep of the bearing.

**It is not a bound.** We let the computer look for manoeuvres that learn much and show little, with a sweep of at least 5 degrees and both boats at least 300 metres apart. The smallest products it found were 0.37, 0.24 and 0.12 for pushes of 1, 3 and 10 percent of the distance. So a clever manoeuvre can learn up to eight times more precisely than the trade suggests.

*An estimator that reaches it.* In one encounter, with 0.1 degrees of noise and 1,000 tries, a least-squares fit had a spread of 6.6 percent in the distance. The least possible is 6.2.

**When the bearing stands still** (a collision course) the theorem does not apply. Neither side then knows the closing speed from bearings, and both suffer. In our example the product was between 0.62 and 1.25, depending on the moment for which the distance is asked. If both know the time to contact, both sides are again measured against the same space, and the product again tends to 1.

## 5. Using it

- **Before trusting a distance from bearings, ask whether the push showed.** Fit a steady course to your own bearings alone, without the push. If it fits within the noise, little or nothing has been learned, however hard the engine worked.
- **The misfit is roughly the precision.** With $`n`$ looks and $`\chi^2`$ the sum of squared misfits in sigmas, take $`d^2 = \chi^2 - (n - 3)`$, since noise alone gives $`n-3`$. A small push with $`d = 20`$ gives the distance to roughly 5 percent. On a collision course, do not use this.
- **For shy animals** it is a planning rule: with bearings alone, precision has to be paid for by a visible change of course. A tester planned whale watching with it. If the boat's heading may swing by 10 degrees, a distance of 1,500 metres cannot be had in three minutes. With 20 degrees it is known to 12 percent (median of 300 simulated encounters), and with 45 the plan promises 5. If the whale turned by 30 degrees half way, the error was 90 percent. See [`playtests/whales`](playtests/whales).
- **When computing,** measure positions in units of the distance and times in units of the watch before asking whether a matrix is singular. In metres and seconds, good data looks singular.

## 6. What was known, and what we could not find

The condition for motions of a given degree is in [1], and motion camouflage in [2]. That manoeuvres exist which teach nothing is well known in tracking. We looked for the link between the two, for Corollary 3 and for the trade of Theorem 4, and did not find them stated. The most likely place we could not read is the work of Jauffret and others on smoothly manoeuvring observers [3]. That is a report on our search, not a claim of priority. The proofs are short, and someone may well have them.

## 7. Limits

- **Bearings only.** With apparent size every push teaches (paper 5). It then also shows in our apparent size, and a trade of the same kind should hold. We have not worked it out.
- The other must hold a steady course, or a motion in a known $`V`$.
- $`d`$ is what a perfect observer could conclude who knows what turn to look for. A real one, who does not, is less sure. And see section 4: the trade is a rule for small pushes, not a bound.
- Simulated throughout. **This is not a lookout, and nothing here should steer a boat.**

## References

1. E. Fogel and M. Gavish, *Nth-order dynamics target observability from angle measurements*, IEEE Trans. Aerospace and Electronic Systems 24(3), 1988, [doi:10.1109/7.192098](https://doi.org/10.1109/7.192098).
2. E. W. Justh and P. S. Krishnaprasad, *Steering laws for motion camouflage*, [arXiv:math/0508023](https://arxiv.org/abs/math/0508023).
3. C. Jauffret, A.-C. Pérez and others, *Observability: Range-Only Versus Bearings-Only Target Motion Analysis When the Observer Maneuvers Smoothly*, IEEE Trans. Aerospace and Electronic Systems, 2017. We know only its abstract.
