#!/usr/bin/env python3
import json, collections
HERE = ""
py = json.load(open(HERE + "out_py.json"))
js = json.load(open(HERE + "out_js.json"))
kinds = py["kinds"]
N = len(kinds)
print("directions:", N, collections.Counter(kinds))
names = ["exact", "d64_o0", "d64_o1", "f32_o0", "f32_o1", "exact_nodet"]

def diff(a, b, lvl_idx, mask=None):
    return sum(1 for i in range(N) if (mask is None or mask(i)) and a[i][lvl_idx] != b[i][lvl_idx])

print("\n== cross-language disagreement, level 20 (Python vs JS) ==")
for n in names:
    dd = diff(py[n], js[n], 2)
    print(f"{n:14s} py!=js at L20: {dd:6d}  ({100*dd/N:.3f}%)   L12: {diff(py[n], js[n], 0)}  L16: {diff(py[n], js[n], 1)}")

print("\n== within-language order disagreement, level 20 ==")
for a, b in [("d64_o0", "d64_o1"), ("f32_o0", "f32_o1")]:
    print(f"py {a} vs py {b}: {diff(py[a], py[b], 2)}   js: {diff(js[a], js[b], 2)}")
print("py f32_o0 vs js f32_o1 (different compile order):", diff(py["f32_o0"], js["f32_o1"], 2))

print("\n== each float key against the exact key (Python exact), level 20 ==")
ex = py["exact"]
for n in ["d64_o0", "d64_o1", "f32_o0", "f32_o1"]:
    wrong = [i for i in range(N) if py[n][i][2] != ex[i][2]]
    # collisions: float key shared with a direction in a different exact cell
    seen = collections.defaultdict(set)
    for i in range(N): seen[py[n][i][2]].add(ex[i][2])
    coll = sum(1 for i in range(N) if len(seen[py[n][i][2]]) > 1)
    kc = collections.Counter(kinds[i] for i in wrong)
    print(f"{n:8s} wrong keys: {len(wrong):5d} ({100*len(wrong)/N:.2f}%)  in a shared float key: {coll}  by kind: {dict(kc)}")

print("\n== exact-rule misuse: dropping the sign of det ==")
print("exact_nodet returned no face for", sum(1 for x in py["exact_nodet"] if x[0] == "none"), "directions")
bad = sum(1 for i in range(N) if py["exact_nodet"][i][2] != ex[i][2])
print("keys differing from exact:", bad, "of", N)
print("float no-face counts (py):", {n: sum(1 for x in py[n] if x[0] == "none") for n in ["d64_o0","d64_o1","f32_o0","f32_o1"]})
