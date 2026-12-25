# Relationships First

**What a number means when only ratios are real: weights, zoom and the view from the cockpit**

*2026-12-24. The question is Casey's. Every number here is printed by `relative/run.sh`, in about a minute.*

## The question

We store everything as absolute numbers: a weight is 0.0371, a boat is 812.4 metres off, a point is at 1.000000119. Then we spend our effort on keeping those numbers precise. What if the relationships came first, and the absolute number only when somebody asks for it?

> To a pilot the view ahead is flat. Thrust adds a direction to it, like time in the song that is the flight. But time is the steady thrust that everything else is calibrated to, and the engine's thrust is what changes the pushes and pulls on the machine.

That turns out to be a precise statement, and in three places a provable one.

## 1. Weights: the absolute size was never there

Take a neuron. Multiply everything that comes in by three, and divide everything that goes out by three. With the usual ReLU activation the network computes exactly the same thing. So the *size* of a weight says nothing. Only relationships between weights do.

We rescaled every hidden neuron of a small trained network at random, by factors that differ up to 2,338 times. The outputs agree to 14 digits. Then we stored both versions in few bits, in the usual way and by relationships:

| Bits | One grid for the layer: as trained / rescaled | One grid for each neuron: as trained / rescaled | **Relationships first: either one** |
|---|---|---|---|
| 8 | 98.2% / **36.6%** | 98.2% / 97.0% | **98.2%** |
| 6 | 98.2% / **8.0%** | 98.2% / 91.8% | **98.2%** |
| 4 | 97.4% / **10.1%** | 98.4% / 57.3% | **98.4%** |
| 3 | 94.8% / 10.1% | 98.4% / 27.2% | 87.1% |

The same function, and one of its two pictures falls apart. "Relationships first" means: before storing, turn each neuron until what comes in is as large as what goes out. All rescaled versions of a network share that one picture, and ours agreed to 15 digits. This step is known in practice as cross-layer equalization [1], and the theory of what is left when all rescaling is taken away is an active subject [2, 3].

**What is left** can be written down. For any rectangle of four weights, the *cross ratio*

    (w[i,j] * w[k,l]) / (w[i,l] * w[k,j])

does not change under any rescaling of rows and columns. We tried 100,000 and none moved by more than one part in 10^15. In a 128 x 128 matrix, 255 numbers are only scale and 16,129 are relationships. For those who know our other work: going round such a rectangle is going round a loop, and the cross ratio is its holonomy.

**Where ratios lose.** It is tempting to go all the way and store each weight *as* a ratio, a whole number of steps up or down a scale such as the golden one. Multiplying is then only adding. But a neuron *adds*, and what matters in a sum is the absolute error of each part. On Gaussian numbers a ratio grid makes 1.2 times the squared error of an even one at 4 bits and 1.7 times at 8. In the network, steps of sqrt(phi) were as good as any at 6 and 8 bits (98.6 percent) and useless at 4 (38 percent), because so few steps do not reach small enough.

So: relationships *between* neurons, even steps *inside* one. The first is free. The second is not.

## 2. Zoom: finer never means harder

The Mandelbrot set at the point *i* is a good place to test this, because the orbit of *i* is i, -1+i, -i, -1+i, -i and so on for ever: whole numbers, no rounding. Write that one orbit exactly, and every other point as its *difference* from it:

    d -> 2 Z d + d^2 + d0

Deep-zoom programs work this way [4]. We compared with exact arithmetic:

| Width of the view | Absolute, 64-bit | Relative, 64-bit | **Relative, 32-bit** |
|---|---|---|---|
| 10^-8 | 100% right | 100% | 100% |
| 10^-14 | 89% | 100% | 100% |
| 10^-20 | **0%** | 100% | 100% |
| 10^-30 | 0% | 100% | **100%** |

**Half the bits, sixteen orders of magnitude deeper, and no errors.** The precision was not missing. It was being spent on saying where we are, over and over, in place of how things differ.

And the picture does not change on the way down. The orbit's multiplier is 4 + 4i, so magnify 5.66 times, turn by 45 degrees, and the same view comes back with every count two higher. That is a theorem of Tan Lei's, for which [5] gives a short proof. We saw it at 92.5 percent of points at width 10^-2, 99.6 at 10^-4, and every single one from 10^-8 to 10^-128.

**The same is true inside the solids.** The cells of [the golden module](golden-geometry-paper.md) are cut into four by one step, `w -> 2w - S` or `S - 2w`. It is the same step at every depth, on whole numbers, and no depth is harder than another. On the golden lattice a zoom by phi is just (a, b) -> (b, a + b), in any number of dimensions. This is what "recursive resolution does not change the mathematics" means, exactly.

**What it does cost is the address.** Each step down adds its bits: two for a cut into four, about 0.69 a dimension for a zoom by phi. No encoding escapes that. What it escapes is paying for the *whole* address in every calculation. An absolute 32-bit number loses two marks a 2^24th apart. An address and a small offset never do.

## 3. The cockpit: what a steady clock tells, and what takes a push

A camera, an eye or a sounder sees *directions* and *apparent sizes*, never distances. Make a boat ten times as far, ten times as large and ten times as fast, and every bearing is the same. Two worlds, one view.

**Yet with a clock, the most important number is there.** Divide the apparent size by how fast it grows, and you have the time left until contact. No distance, no size, no speed:

| | True time left 40 s | 20 s | 10 s |
|---|---|---|---|
| 1.2 m wide, 80 m off, 1 m/s | 40.0 ± 0.2 | 20.0 | 10.0 |
| 12 m, 800 m, 10 m/s | 40.0 ± 0.2 | 20.0 | 10.0 |
| 120 m, 8,000 m, 100 m/s | 40.0 ± 0.2 | 20.0 | 10.0 |

Three different worlds, one song at one tempo. How near it will pass comes out as a ratio too, in widths of the *other* boat: we got 0.95, 4.8 and 19.4 where the truth was 1, 5 and 20. A bearing that stands still while the size grows is the seaman's oldest warning, and it is pure relationship.

This only works because **time does not scale**. It is the one measure the pilot and the world share. Everything else is calibrated to it, just as the quotation says.

**And the engine?** Suppose we want the actual distance. On a steady course it cannot be had from bearings, however long and however well one looks. We computed how many of the four unknowns (where the other is, and how it moves) can be found:

| Own motion | Can be found |
|---|---|
| Steady course | **3 of 4** |
| One turn | 4 of 4 |
| More thrust on the same course | 4 of 4 |

The missing one is the scale. A push of the engine brings it in, because the boat's own acceleration can be *felt*, and that is an absolute thing to compare the view with. This has been known in sonar since 1980 [6]. It is also the difference the pilot drew: the clock gives the relationships, and thrust gives them their size.

## 4. One idea in three places

| | What is only convention | What is real | What fixes the scale |
|---|---|---|---|
| A network | the size of each neuron's weights | cross ratios | nothing: it never matters |
| A zoom | where the origin is | differences, and the step between levels | the one reference written exactly |
| A flight | distance and size | bearings, growth, time to contact | a push of the engine |

A recipe follows from it:

1. **Find what can be changed without changing anything.** That part of your numbers is not information.
2. **Fix it once, by a rule,** so that equal things are stored equally.
3. **Spend the precision on what is left.**
4. **Bring in the absolute only where something absolute acts:** a sum, a force, a clock.

## What we have not shown

- The network is small, with one activation. ReLU is what makes the rescaling exact. With others it is only approximate, or absent, and attention layers have a richer symmetry than this one.
- The time-to-contact test uses a steady approach and little noise. Waves, a target that turns, or a size that changes with aspect will all make it worse. **It is not a lookout, and nothing here should steer a boat.**
- Whether *training* in relationships from the start gives better networks. Others are working on it [3], and it is the experiment to do next.

## References

1. M. Nagel and others, *A White Paper on Neural Network Quantization*, section 3.2, [arXiv:2106.08295](https://arxiv.org/abs/2106.08295).
2. A. Gonon, N. Brisebarre, E. Riccietti and R. Gribonval, *A Rescaling-Invariant Lipschitz Bound Based on Path-Metrics for Modern ReLU Network Parameterizations*, [arXiv:2405.15006](https://arxiv.org/abs/2405.15006).
3. A. Lebeurrier, T. Vayer and R. Gribonval, *Path-conditioned training: a principled way to rescale ReLU neural networks*, [arXiv:2602.19799](https://arxiv.org/abs/2602.19799).
4. *Mathematical background* of [Fractalshades](https://gbillotey.github.io/Fractalshades-doc/math.html), which credits the idea to K. I. Martin.
5. D. Calegari, *Surgery sequences and self-similarity of the Mandelbrot set*, [arXiv:2202.09832](https://arxiv.org/abs/2202.09832).
6. S. C. Nardone and V. J. Aidala, *Necessary and Sufficient Observability Conditions for Bearings-Only Target Motion Analysis*, 1980, [ADA102073](https://apps.dtic.mil/sti/pdfs/ADA102073.pdf).
