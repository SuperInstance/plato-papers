# One Principle, Five Places

**Say what is conventional once, exactly, and spend the precision on the rest**

*Paper 6 of 6 in [the series](README.md). 2026-12-24. Every number is printed by [`experiments/p6_log.py`](experiments/p6_log.py).*

**Abstract.** The five papers before this one share a pattern: a quantity is split into a move from a group, handled exactly or dropped, and a small remainder, which gets the precision. We state the pattern, show where each paper fits, and say when the move may be dropped and when it must be kept. As a proof of concept we keep a boat's log in 11 bytes a second. In three worlds of 1, 3 and 10 times the size the logs are the same, byte for byte, for as long as the course is steady. Two seconds after the engine pushes they have parted, and from then on the size of the other boat can be read from the log.

![Three logs that are one until the engine pushes](figures/6-log.png)

## 1. The pattern

Let a group $`G`$ of moves act on the states $`X`$ of something. A *canonical form* picks one state from each family of states that moves connect. Every state is then

```math
x = g \cdot c, \qquad g \in G,\quad c \text{ canonical.}
```

There are two cases, and it matters which one we are in.

**Drop $`g`$** when nothing we care about depends on it.

**Proposition 1.** Let $`\pi(x) = c`$ be the canonical form. A way of storing $`E`$ gives equal bytes to states that moves connect if and only if $`E(x) = E(\pi(x))`$ for all $`x`$. So nothing is lost by putting things in canonical form first.

*Proof.* If $`E`$ is constant on each family, then $`E(x) = E(\pi(x))`$, since both are in the same one. Conversely, connected states have the same $`\pi(x)`$. ∎

**Keep $`g`$, exactly,** when it matters. It is then an address, and costs its bits once.

**Proposition 2.** Suppose distances do not change under $`G`$, and $`g`$ is stored without error. Then the error of $`x`$ is the error of $`c`$, everywhere the same.

*Proof.* $`|g c - g c'| = |c - c'|`$. ∎

The propositions are simple. What takes work is to find $`G`$, and a canonical form that is quick to compute and leaves a small remainder. This idea is old: it is Cartan's moving frame, and machine learning calls it canonicalization [1, 2].

| Paper | The moves $`G`$ | What happens to $`g`$ | The remainder | What it buys |
|---|---|---|---|---|
| [1. Rooms](1-dodecahedral-rooms.md) | 60 turns of the icosahedron | kept: 6 bits | a point in a small dodecahedron | one error bound for all attitudes |
| [2. Cells](2-golden-cells.md) | length of the direction; the cuts | length dropped; cuts kept as the address | weights in the golden ring | the same address on every machine |
| [3. Networks](3-the-shape-of-a-network.md) | rescaling and order of neurons | dropped: it never matters | balanced weights | one form, one fingerprint |
| [4. Zoom](4-finer-is-not-harder.md) | shift and magnification | kept once, for all pixels | differences from one orbit | 32 bits where 64 fail |
| [5. Clock and thrust](5-clock-and-thrust.md) | scale of the world | unknown, until a push | positions in lengths of the thing seen | what can be known, and when |

The last line is the odd one. There, $`g`$ is not ours to drop or keep. It is hidden from us, and **only something absolute brings it back**: a force we can feel. In a network nothing absolute ever acts, and the scale never matters. On a boat it matters a great deal.

## 2. A log that uses all of it

One line a second, 11 bytes:

| Field | Bytes | From |
|---|---|---|
| Our attitude | 5 | rooms: which room (6 bits), odd or even (1), three halves (11 each) |
| Direction of the other boat | 4 | golden cell after 13 cuts |
| Its distance, *in lengths of itself* | 2 | a ratio, in steps of 1/1024 of a doubling |

No metre appears anywhere. The time is the number of the line: the steady clock that everything else is written against.

We ran three worlds. The other boat is 12, 36 or 120 metres long and starts 3.5, 10.5 or 35 kilometres off, at speeds in the same proportion. Our own boat rolls and yaws in the same seaway. At 60 seconds, in every world, our engine starts a push of 0.05 m/s².

**Before the push,** all three logs are identical, to the byte. Theorem 1 of paper 5 says they may be. The canonical form is why they are.

**After it,** the log of the tenfold world differs from the first after one second, and that of the threefold world after two.

**Reading it back.** A reader who has only the log and the record of our own push solves the linear problem of paper 5:

| After | World 1 (12 m) | World 2 (36 m) | World 3 (120 m) |
|---|---|---|---|
| 60 s | cannot be known | cannot be known | cannot be known |
| 70 s | 11.0 | 41.7 | 140 |
| 80 s | 12.1 | 34.3 | 121 |
| 120 s | **11.99** | **35.9** | **119** |

And since everything before was written in lengths of the other boat, *the whole log gets its metres at once, backwards too*: the distance at 60 seconds, unknown then, comes out as 2,253 m (true 2,256), 6,750 (6,767) and 22,402 (22,556).

There is no noise here beyond the rounding of the log itself. Paper 5 has the figures with noise.

## 3. Against the usual fields, at the same size

| | Ours: worst / mean | Usual code: worst / mean |
|---|---|---|
| Attitude, 40 bits, any rotation | **0.0227°** / 0.0150° | 0.0392° / **0.0133°** (smallest three) |
| Attitude, 40 bits, this boat | **0.0225°** / 0.0150° | 0.0228° / **0.0124°** |
| Direction, 32 bits | **0.0030°** / 0.0013° | 0.0035° / 0.0013° (octahedral) |

So: smaller worst errors, and for the attitude a larger average one. For this boat the difference in the worst error is nothing.

**And the usual way was invariant too.** We wrote the last two fields a second time, from 32-bit metres with an octahedral code. On the steady course those lines were also equal in all three worlds. The reason is the choice of *what* to store, direction and ratio, and any sensible code inherits it. What exactness adds is that the first is a theorem and the second is luck that holds until a number sits on an edge. Paper 2 shows how often that is as cells get finer.

## 4. Two rocks

- **Our first layout of the attitude was worse than smallest three**: 0.048 degrees at 39 bits. We had stored three whole numbers in full, although in this lattice they are always all even or all odd. A good lattice with a careless layout loses to a plain one.
- **Not everything wants to be a ratio.** Distance does, here. Weights inside one neuron do not, because a neuron adds, and sums care about absolute errors. That is in [Relationships First](../relationships-first-paper.md).

## 5. A recipe

1. Ask what can be changed without changing anything you can see or use. That is $`G`$.
2. If nothing depends on it, put things in canonical form and forget it.
3. If something does, store it once, exactly, and give the precision to the remainder.
4. If it is hidden, do not guess it. Write in units of what you *can* see, and wait for something absolute to act.

## 6. What is open

- A canonical form that also lines up *different* networks. Ours does not (paper 3).
- The log with a real camera, real noise and a boat that turns. Ours is a simulation.
- Curved walls for the rooms, worth one percent (paper 1).
- Training in canonical form from the start.

## References

1. *A Canonicalization Perspective on Invariant and Equivariant Learning*, [arXiv:2405.18378](https://arxiv.org/abs/2405.18378).
2. S.-O. Kaba and others, *Equivariance with Learned Canonicalization Functions*, [arXiv:2211.06489](https://arxiv.org/abs/2211.06489).
