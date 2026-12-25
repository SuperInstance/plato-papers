# The Clock and the Thrust

**What a pilot can know from a flat view, and what takes a push**

*Paper 5 in [the series](README.md). 2026-12-24. Every number is printed by [`experiments/p5_clock.py`](experiments/p5_clock.py).*

> To a pilot the view ahead is flat. Thrust adds a direction to it, like time in the song that is the flight. But time is the steady thrust that everything else is calibrated to, and the engine's thrust is what changes the pushes and pulls on the machine.
>
> *Casey, 2026-12-24*

**Abstract.** We make this statement precise. An observer sees the direction and the apparent size of something moving steadily, and has a clock. On a steady course, everything about the encounter can be known except one number, its scale. No length of looking helps. Any push of the observer's own engine reveals that number, provided size is seen as well as direction. With direction alone there are exceptions. We give a formula for one: a steady thrust that teaches nothing. It turns out to be the thrust that would bring the two together.

![Three worlds with one view, and what a push does to them](figures/5-one-view.png)

## 1. Setting

The other is at $`p + tv`$ and has size $`S`$. We are at $`o + tu + a(t)`$, where $`a(0) = \dot a(0) = 0`$: the part of our motion that is *not* steady, and which our own instruments can feel. The relative position is

```math
r(t) = r_0 + t\,w - a(t), \qquad r_0 = p - o,\quad w = v - u .
```

We see the direction $`r/|r|`$ and the apparent size $`\theta = S/|r|`$, in two dimensions or three. We know $`t`$, $`u`$ and $`a`$. Together, direction and apparent size are the same as knowing the vector $`y(t) = r(t)/S`$: *where it is, measured in lengths of itself*.

## 2. A steady course leaves one thing out

**Theorem 1.** Let $`a = 0`$. For every $`k > 0`$ the encounter $`(k r_0, k w, k S)`$ looks exactly the same as $`(r_0, w, S)`$ at all times. Nothing else does.

*Proof.* $`y(t) = (r_0 + tw)/S`$ is unchanged by $`k`$. Conversely, $`y`$ is a straight line in time, and gives $`r_0/S`$ and $`w/S`$, which is everything up to $`k`$. ∎

The picture on the left shows three such worlds. On a steady course their bearings differ by exactly 0 and their apparent sizes by rounding.

## 3. What the clock gives

**Corollary 2.** Everything that does not change with $`k`$ can be known on a steady course. In particular:

- the time to closest approach, $`-\,r_0\cdot w/|w|^2`$, and on a collision course the *time to contact*, $`\theta/\dot\theta`$,
- how close it will pass, counted in lengths of itself.

This needs the clock. If only the order of the pictures were known and not the times, $`t \to t/c`$, $`w \to cw`$ would be a second freedom, and even "how long until" would be lost. *Time is the one measure the observer and the world share.*

*With noise.* The size of the world cancels in the apparent size, so what a test can show is only what noise does. With 0.02 milliradians of it and four seconds of looking, on a collision course, the estimate was 40.0 ± 0.2 with 40 seconds left, and 10.00 with 10 left.

## 4. What the push gives

**Theorem 3.** If $`a`$ is not zero throughout the time we look, direction, apparent size and the clock determine everything, scale included.

*Proof.* Suppose $`(r_0, w, S)`$ and $`(r_0', w', S')`$ look the same. Then

```math
\frac{r_0 + tw - a(t)}{S} = \frac{r_0' + tw' - a(t)}{S'}
\quad\Longrightarrow\quad
a(t)\left(\frac1S - \frac1{S'}\right) = \text{a straight line in } t .
```

$`a`$ starts with value and slope zero, so if it were a straight line it would be zero throughout. Hence $`S = S'`$, and then the rest agrees too. ∎

**Any push at all, in any direction.** It also gives a way to compute: $`y(t) = A + Bt - a(t)/S`$ is linear in the unknowns $`A`$, $`B`$ and $`1/S`$, so ordinary least squares finds the size. [Paper 6](6-one-principle.md) does this.

*How well.* With bearings good to 0.2 degrees and sizes to 2 percent, two looks a second, and an encounter 1,750 metres off, the least possible error of the distance after 60 seconds is infinite on a steady course, **3 percent** after a turn at 30 seconds, and 12 percent with a gentle steady thrust. The middle picture shows how badly a world of the wrong size fits. For the steady course, none fits badly.

## 5. Directions alone: the thrust that teaches nothing

Without apparent size, pushing is not always enough. That is known, and [1, 2] give general conditions. Two cases are worth having in plain form. Here we are in the plane, and $`x \times y = x_1y_2 - x_2y_1`$.

**Proposition 4.** *(A turn.)* Let the course change once, by $`\Delta u \ne 0`$ at time $`T`$, and let us look before and after. The scale is found from bearings, unless the bearing stood still before the turn and $`\Delta u`$ points along the line between the two.

*Proof.* Another encounter with the same bearings has $`r' = r + \delta(t)`$ with $`\delta`$ a straight line in $`t`$ and $`\delta \times r = 0`$. *If the bearing was changing:* before $`T`$ we have $`r = r_0 + tw`$ with $`r_0 \times w \neq 0`$, and $`\delta \times r = 0`$ forces $`\delta = \kappa\,(r_0 + tw)`$ for a constant $`\kappa`$, and so for all time. After $`T`$ we need $`\kappa\,(r_0 + tw) \times \Delta u = 0`$ for all $`t > T`$. Then $`r_0`$ and $`w`$ would both be parallel to $`\Delta u`$, which is excluded, so $`\kappa = 0`$. *If it stood still:* $`r_0`$ and $`w`$ lie along one line $`\ell`$. Before $`T`$ this forces only $`\delta \parallel \ell`$. After $`T`$, if $`\Delta u`$ is not along $`\ell`$, then $`r`$ leaves $`\ell`$ and $`\delta \times r = 0`$ forces $`\delta = 0`$. If it is, any $`\delta \parallel \ell`$ will do. ∎

*In plain words:* if something stays on a constant bearing, going faster or slower straight towards it or away from it will not tell you how far it is by bearings. Turning will.

**Proposition 5.** *(A steady thrust.)* Let $`a(t) = \tfrac12\alpha t^2 c`$ with $`c`$ a fixed direction, and suppose the bearing is not standing still at the start and the thrust is not along the first line of sight or along $`w`$: $`r_0 \times w \ne 0`$, $`r_0 \times c \neq 0`$, $`w \times c \neq 0`$. Then the scale is found from bearings for every $`\alpha \neq 0`$ except one:

```math
\alpha^* = \frac{-2\,(r_0 \times w)(w \times c)}{(r_0 \times c)^2} .
```

*Proof.* Put $`\delta = \delta_0 + t\delta_1`$ and collect powers of $`t`$ in $`\delta \times (r_0 + tw - \tfrac12\alpha t^2c) = 0`$, with $`\alpha \neq 0`$:

- $`t^0`$: $`\delta_0 \times r_0 = 0`$, so $`\delta_0 = \gamma r_0`$.
- $`t^3`$: $`\delta_1 \times c = 0`$, so $`\delta_1 = \beta c`$.
- $`t^1`$: $`\gamma\,(r_0 \times w) = \beta\,(r_0 \times c)`$.
- $`t^2`$: $`\beta\,(c \times w) = \tfrac12\alpha\gamma\,(r_0 \times c)`$.

A solution other than zero needs $`\beta = \gamma (r_0 \times w)/(r_0 \times c)`$ and $`\gamma \ne 0`$. Put into the last line, this gives $`\alpha^*`$. For $`\alpha = 0`$ the scale is lost by Theorem 1. ∎

*Check.* In our example $`\alpha^* = 0.0415`$ m/s². The number that measures how much is learned (the smallest singular value of the problem) is $`8\cdot10^{-5}`$ at half that thrust, $`6\cdot10^{-6}`$ one percent away from it, and $`4\cdot10^{-17}`$, which is zero, at it. In 1,000 random encounters the formula found the blind thrust every time.

**Corollary 6.** *The blind thrust is the thrust that brings the two together.* If the distance measured across $`c`$ is closing, $`r = 0`$ at the time $`t^* = -(r_0 \times c)/(w \times c)`$. (If it is opening, $`t^*`$ is in the past.)

*Proof.* At $`t^*`$, $`(r_0 + t^*w) \times c = 0`$, so $`r_0 + t^*w = \lambda c`$. Crossing with $`r_0`$ gives $`t^*\,(r_0 \times w) = \lambda\,(r_0 \times c)`$. Then $`\tfrac12\alpha^* t^{*2} = -(r_0 \times w)/(w \times c) = t^*(r_0 \times w)/(r_0 \times c) = \lambda`$, and $`r(t^*) = \lambda c - \lambda c = 0`$. ∎

On a steady course the encounter that hides its distance from a change of speed is a collision course (Proposition 4). Under steady thrust it is again the one that ends in a meeting. *Check:* in our example the two would meet after 128.6 seconds, and the computed distance then is $`10^{-13}`$ metres.

It is a gentle thrust of an ordinary size, not a curiosity at infinity. So: **see the size too, or turn.** The hypotheses here are more than is needed. We chose them to keep the proof short.

## 6. Using it

**From an accelerometer to $`a(t)`$.** Turn the readings into world axes with the attitude, and integrate twice from zero at the moment the steady course ends. **First find the sensor's offset:** average its readings while the course is steady and the engine off, and take that away. For a boat that does not turn this is enough. In a [play test](playtests/README.md) with an offset of 0.025 m/s² the size came out 75 percent wrong without this step, and 7 percent with it.

**From looks to a size.** Each look gives $`y_i`$, the direction times the distance in lengths. Solve $`y_i = A + Bt_i - a(t_i)/S`$ by least squares, *each row divided by its distance in lengths*, because the errors grow with it. The solution always gives a number. Whether it means anything is told by its error bar: if the error of $`1/S`$ is not well below $`1/S`$, nothing is known yet.

**Errors to expect, before you build.** For one look, a bearing error $`\sigma_\beta`$ is an error $`D\sigma_\beta`$ across the line, and a share $`f`$ of the size is $`fD`$ along it. An offset averaged over $`n`$ readings with noise $`\sigma_a`$ is known to $`\sigma_a/\sqrt n`$, and after a time $`T`$ this has become $`\tfrac12T^2\sigma_a/\sqrt n`$ of position. Compare that with the push itself, $`\tfrac12AT^2`$: *the size can never be known better than the offset is known against the push.*

**Which push, and how long:** [paper 8](8-the-best-push.md).

## 7. What was known

That own acceleration is needed goes back to the sonar work of [1], and [2] treats three dimensions. That apparent size removes the restrictions on *how* one must move is the theme of [3]. That a camera with an accelerometer cannot find scale at constant speed is well known in robotics, for instance [4]. We have not seen the formula for $`\alpha^*`$, or Corollary 6, written out. They are a special case of the conditions in [1] and may well have been.

## 8. Limits

- The other must hold its course and speed. If it can manoeuvre, a push of ours and a turn of its own can look alike.
- We assume our own $`a(t)`$ is known. An accelerometer with an unknown constant error can hide the scale again: its error is fixed in the boat's own axes, and so is a steady engine, so the two cannot be told apart, even while the boat turns. A thrust that *changes* in the boat's axes, such as switching the engine on, does tell.
- Apparent size is assumed not to change with aspect. For a real boat turning in view, it does.
- **This is not a lookout, and nothing here should steer a boat.**

## References

1. S. C. Nardone and V. J. Aidala, *Necessary and Sufficient Observability Conditions for Bearings-Only Target Motion Analysis*, 1980, [ADA102073](https://apps.dtic.mil/sti/pdfs/ADA102073.pdf).
2. S. E. Hammel and V. J. Aidala, *Observability Requirements for Three-Dimensional Tracking via Angle Measurements*, IEEE Trans. Aerospace and Electronic Systems, 1985.
3. *A Bearing-Angle Approach for Unknown Target Motion Analysis Based on Visual Measurements*, [arXiv:2401.17117](https://arxiv.org/abs/2401.17117).
4. H. Hailu and B. Gebregziabher, *Motion as a Sensing Modality for Metric Scale in Monocular Visual-Inertial Odometry*, [arXiv:2603.26740](https://arxiv.org/abs/2603.26740).
