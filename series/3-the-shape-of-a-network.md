# One Network, Many Costumes

**Which part of a network's numbers says something**

*Paper 3 in [the series](README.md). 2026-12-24. Every number is printed by [`experiments/p3_networks.py`](experiments/p3_networks.py).*

**Abstract.** In a network with ReLU activations, each hidden neuron can be rescaled, and the neurons of a layer reordered, without changing any output. So a list of weights is one of infinitely many costumes for the same function. We prove that rescaling has one distinguished representative and, for a single matrix, that ratios around rectangles are what is left when scale is removed. We show three consequences in small trained networks: storing at 4 bits fails in the wrong costume and works in the right one; one fingerprint is shared by 200 disguises; and averaging a network with itself in disguise destroys it unless both are first put in the common form.

![One layer of one network in three costumes, and the form they share](figures/3-one-function.png)

*Above: 48 x 48 weights of the same trained network, as trained and twice in disguise. All three compute the same outputs. Below: their canonical form, and its fingerprint.*

## 1. Setting

Layer $`k`$ computes $`x_k = \sigma(W_k x_{k-1} + b_k)`$, and the last layer has no $`\sigma`$. Take a hidden neuron $`i`$, multiply all that enters it (its row of $`W_k`$, and $`b_{k,i}`$) by $`a > 0`$, and divide all that leaves it (its column of $`W_{k+1}`$) by $`a`$. If $`\sigma(ax) = a\,\sigma(x)`$ for all $`a > 0`$, every output stays the same. ReLU and leaky ReLU have this property. Tanh and SiLU do not.

Write $`a = e^{s}`$, one $`s`$ for each hidden neuron. The inputs, the constant input that carries the bias, and the outputs have $`s = 0`$ and cannot be rescaled.

## 2. The one balanced version

**Theorem 1.** Suppose every hidden neuron lies on a path of non-zero weights from an input or bias to an output. Then among all rescalings exactly one has the smallest sum of squares of weights and biases. It is the only one in which, for every hidden neuron, the squares of what enters add up to the squares of what leaves.

*Proof.* A weight $`w`$ from neuron $`j`$ to neuron $`i`$ becomes $`w\,e^{s_i - s_j}`$, so the sum of squares is $`F(s) = \sum w^2 e^{2(s_i - s_j)}`$, a sum of exponentials of linear functions, and convex.

*Strictly:* along a direction $`u`$ the second derivative is $`\sum 4w^2 e^{2(s_i-s_j)}(u_i - u_j)^2`$. It vanishes only if $`u_i = u_j`$ across every non-zero weight. Follow a neuron's path to an output, where $`u = 0`$: then $`u = 0`$ everywhere.

*A minimum exists:* along a ray $`s = \lambda u`$ with $`u \ne 0`$, take a neuron with $`u_i \ne 0`$ and its path from input to output. The value of $`u`$ starts at 0, is not 0 at $`i`$, and ends at 0, so somewhere on the way it goes up. The term of that weight grows without bound. A convex function that grows without bound along every ray has a minimum, and strict convexity makes it unique.

*What it looks like:* setting $`\partial F/\partial s_i = 0`$ gives (squares in) $`-`$ (squares out) $`= 0`$, and a convex function has no other stationary points. ∎

**Finding it.** For one neuron alone the best factor is $`a = \sqrt{\text{norm out}/\text{norm in}}`$. Going through the layers and repeating lowers $`F`$ at every step and converges to the minimum. This is known as equi-normalization [1], and in a max-norm version as cross-layer equalization [2].

**Order.** After balancing, the norm of what enters a neuron no longer depends on the costume. Sorting the neurons of each layer by it removes the reordering too, as long as no two norms are equal. We call the result the *canonical form*.

## 3. What is left of one matrix is ratios

**Proposition 2.** For four non-zero weights at the corners of a rectangle in $`W_k`$, the cross ratio

```math
\frac{W_{ij}\,W_{kl}}{W_{il}\,W_{kj}}
```

is unchanged by every rescaling. If all entries of two matrices are non-zero, they are rescalings of each other by rows and columns with factors of any sign exactly when all cross ratios agree.

*Proof.* The factors of rows $`i, k`$ and columns $`j, l`$ each appear once above and once below. Conversely, if $`V`$ and $`W`$ have the same cross ratios, then with $`Q_{ij} = V_{ij}/W_{ij}`$ we get $`Q_{ij} = Q_{i1}Q_{1j}/Q_{11}`$, a row factor times a column factor. ∎

An $`m \times n`$ matrix thus has $`m + n - 1`$ numbers that are only scale and $`(m-1)(n-1)`$ that are relationships. *Check:* over 200,000 rectangles the largest relative change was 8 parts in $`10^{16}`$, which is rounding.

**In a network more is left.** There the factor on a neuron's row is tied to the factor on its column in the next matrix, and inputs and outputs have none. So the products of weights along each path from an input or bias to an output are also unchanged, and they matter. Doubling the middle matrix of our network keeps every cross ratio, and changes an output by 99 percent of the largest one. The signs of the weights are unchanged too, as all factors are positive.

## 4. Demonstrations

Networks for the 8 x 8 digits of scikit-learn, trained on 1,300 images and tested on 497. Disguises multiply each neuron by $`e^{1.5 g}`$, $`g`$ normal.

**Four bits.** One grid for the weights of each layer, biases kept, five networks each:

![Accuracy after storing at 4 bits](figures/3-four-bits.png)

The orange bars are at the level of guessing. Before rounding they were the *same functions* as the green ones. (With one grid for each neuron the fall is softer: [an earlier test](../relationships-first-paper.md) gave 57 percent.)

| Activation, hidden layers | Rescaling changes an output by up to | 4 bits: as trained | Rescaled | Rescaled, then balanced |
|---|---|---|---|---|
| ReLU, 2 | $`6\cdot10^{-16}`$ | 98.0% | 11.2% | **98.1%** |
| ReLU, 4 | $`6\cdot10^{-16}`$ | 96.4% | 9.1% | **97.3%** |
| Leaky ReLU, 2 | $`7\cdot10^{-16}`$ | 98.1% | 10.6% | **97.8%** |
| Tanh, 2 (*control*) | **0.39** | 98.4% | 8.8% | 98.4% |
| SiLU, 2 (*control*) | **0.19** | 97.6% | 11.1% | 97.6% |

Changes are relative to the largest output. For tanh and SiLU the rescaled network is *another function*, as the theory says. (Balancing still helps them here, because it largely undoes the rescaling.)

**A fingerprint.** We made 200 disguises of one network, rescaled and shuffled, and hashed each canonical form after rounding to six decimals. Stored as they were: 200 different hashes. In canonical form: **one**. Making a single weight of the 26,122 one percent larger changed it, and five networks trained from other seeds gave five others.

**An average.** Take two mild disguises of the same network, rescaled a little and shuffled, and average their weights, half and half. As stored, 50 such mixtures scored between 37 and 85 percent. In canonical form, all scored 98.8, like the network itself.

## 5. Using it

A recipe for a model registry, in the order that matters. A tester worked it out by hitting each point in turn:

1. **Check the activation.** ReLU and leaky ReLU only. For tanh the canonical form is *another function*, yet a network and its false disguise get the **same fingerprint**. The hash cannot warn you.
2. **Fold what is linear into the weights.** Batch normalization $`y = Ax + c`$ after an activation goes into the next layer: $`W \to WA`$, $`b \to b + Wc`$. Unfolded, one test fell from 83 to 35 percent on rescaling. Folded, nothing changed.
Batch normalization *before* the activation goes into its own layer, if its scale is positive: $`W \to AW`$, $`b \to Ab + c`$. With a negative scale it cannot be folded.
3. **Prune**, and repeat until nothing changes. A neuron with nothing going out: remove it. A neuron with no weights coming in is a constant, $`\max(0, b)`$: add what it sends on to the next bias, then remove it. Theorem 1 does not hold for such neurons: their best factor is zero or infinite. (Neurons that never fire *for the inputs you use* are another matter. Removing them needs a stated range of inputs. Leave them, or say so.)
4. **Balance.** For each hidden neuron let $`I = \sum(\text{weights in})^2 + b^2`$ and $`O = \sum(\text{weights out})^2`$. Multiply the row and the bias by $`a = (O/I)^{1/4}`$, divide the column by it. Go through the layers again and again, until no factor differs from 1 by more than $`10^{-13}`$. That took about 20 rounds.
5. **Merge** neurons that do the same: rows, with bias, that are multiples of each other by a positive factor. Bring one to the scale of the other, add what leaves them, and balance again.
6. **Sort** by the norm of what enters, and equal norms by the rounded row.
7. **Round and hash.** Turn $`-0`$ into $`0`$ first.
8. **Try it.** Run the original and the canonical form on some inputs, and refuse the file if they differ by more than $`10^{-9}`$ of the largest output. This catches everything the first step missed.

[`playtests/registry`](playtests/registry) has this as working code. It gave one fingerprint for 50 re-exports of a network with a dead neuron, a twin and an unused neuron, and brought 4-bit accuracy back from 10 to 91.6 percent, of 92.2.

**Can a network be recognized after it was stored in 4 bits?** Only roughly. A second tester built an [audit tool](playtests/firmware) that says *same*, *different* or *cannot tell*. In full precision it was right about 100 of 100 honest re-exports and 20 of 20 networks with one weight changed by 1 percent. A 4-bit copy differs from its own original by 12.7 percent in the outputs, and a 1 percent change of one weight disappears in that. A network from another seed is still told apart easily.

## 6. Limits

- **Same fingerprint, same function up to the rounding. Not the other way round.** A change of $`10^{-8}`$ in a weight does not show. And networks can compute the same function in ways that rescaling and reordering do not connect. For which architectures these two are the only freedom is studied in [3, 4].
- **It does not align different networks.** Two networks from different seeds, both canonical, averaged to 81 percent. Sorting by norm is not matching by meaning.
- A fingerprint after rounding can flip if a number sits right on a rounding edge. With differences of $`10^{-15}`$ and steps of $`10^{-6}`$ that is rare, not impossible.
- The networks are small. Attention, normalization layers and shared weights have other symmetries, which this does not treat.
- Trained networks are usually not badly out of balance, so do not expect balancing alone to improve a good 4-bit method. It protects against bad costumes.

## 7. What was known

Most of the theory. Rescaling and its removal are in [1, 2], canonical forms in [5], and networks that respect the symmetry in [6]. Here it is in one place, with a short proof and controls that fail where they should.

## References

1. P. Stock, B. Graham, R. Gribonval and H. Jégou, *Equi-normalization of Neural Networks*, [arXiv:1902.10416](https://arxiv.org/abs/1902.10416).
2. M. Nagel and others, *A White Paper on Neural Network Quantization*, section 3.2, [arXiv:2106.08295](https://arxiv.org/abs/2106.08295).
3. M. Phuong and C. H. Lampert, *Functional vs. parametric equivalence of ReLU networks*, [ICLR 2020](https://iclr.cc/virtual_2020/poster_Bylx-TNKvH.html).
4. *Exploring the Complexity of Deep Neural Networks through Functional Equivalence*, [arXiv:2305.11417](https://arxiv.org/abs/2305.11417).
5. *Geometric Flow Models over Neural Network Weights*, section 4.4, [arXiv:2504.03710](https://arxiv.org/abs/2504.03710).
6. *Monomial Matrix Group Equivariant Neural Functional Networks*, [arXiv:2409.11697](https://arxiv.org/abs/2409.11697).
