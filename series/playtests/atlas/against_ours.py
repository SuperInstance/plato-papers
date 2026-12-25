"""Compare the testers' Python and JavaScript with the reference, at 20 cuts. Run gen_dirs.py first."""
import subprocess
import sys

sys.path.insert(0, "../../experiments")
from golden_cells import cell

import golden_addr

subprocess.run([sys.executable, "run_py.py", "directions.txt", "20", "out_py.txt"], check=True)
subprocess.run(["node", "golden_addr.mjs", "directions.txt", "20", "out_js.txt"], check=True)
py, js = open("out_py.txt").read().split("\n"), open("out_js.txt").read().split("\n")
rows = [r.split() for r in py if r]
print(len(rows), "directions. Python against JavaScript:", sum(a != b for a, b in zip(py, js)), "differ;",
      "against the reference:", sum(cell(tuple(map(int, r[1:4])), 20) != int(r[4]) for r in rows), "differ")
for d in ((3, -1, 2), (1, 2, 3), (-5, 7, 11)):
    print(d, golden_addr.encode(d, 20))
