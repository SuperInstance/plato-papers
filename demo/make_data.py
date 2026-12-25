"""Makes public/data.json: the cell tables, and a small trained network with digits to try it on."""
import json
from pathlib import Path

import numpy as np
import torch
from sklearn.datasets import load_digits

here = Path(__file__).parent
tables = json.loads((here / "../series/experiments/golden_tables.json").read_text())
X, y = load_digits(return_X_y=True)
order = np.random.default_rng(0).permutation(len(X))
X, y = X[order], y[order]
torch.manual_seed(0)
net = torch.nn.Sequential(torch.nn.Linear(64, 32), torch.nn.ReLU(), torch.nn.Linear(32, 10))
opt = torch.optim.Adam(net.parameters(), 3e-3)
A, B = torch.tensor(X[:1300] / 16, dtype=torch.float32), torch.tensor(y[:1300])
for _ in range(80):
    for i in torch.randperm(1300).split(64):
        opt.zero_grad()
        torch.nn.functional.cross_entropy(net(A[i]), B[i]).backward()
        opt.step()
rows = lambda t: [[round(float(v), 4) for v in r] for r in t.detach().numpy()]
line = lambda t: [round(float(v), 4) for v in t.detach().numpy()]
data = {
    "cells": {k: tables[k] for k in ("peaks", "corners", "triangles")},
    "net": [{"W": rows(net[0].weight), "b": line(net[0].bias)}, {"W": rows(net[2].weight), "b": line(net[2].bias)}],
    # one character a pixel: 0 to 16 as 0-9a-g
    "digits": ["".join("0123456789abcdefg"[int(v)] for v in x) for x in X[1300:]],
    "labels": "".join(str(v) for v in y[1300:]),
}
(here / "public/data.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")
print({k: len(json.dumps(v)) for k, v in data.items()})
