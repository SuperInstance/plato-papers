"""Twin neurons with different scales and different outgoing weights: the case the first version missed."""
import numpy as np
from reg import fingerprint, forward

rng = np.random.default_rng(0)
W1, b1, W2, b2 = rng.normal(size=(6, 4)), rng.normal(size=6), rng.normal(size=(3, 6)), rng.normal(size=3)
one = [(W1, b1), (W2, b2)]
part = rng.normal(size=3)  # neuron 2 is split into two, the second three times as large
split = [(np.vstack([W1, 3 * W1[2]]), np.append(b1, 3 * b1[2])), (np.column_stack([W2, part / 3]), b2)]
split[1][0][:, 2] -= part
x = rng.normal(size=(1000, 4))
print("outputs differ by at most %.1e" % np.abs(forward(one, x) - forward(split, x)).max())
print("fingerprints:", fingerprint(one), fingerprint(split), "same" if fingerprint(one) == fingerprint(split) else "DIFFERENT")
