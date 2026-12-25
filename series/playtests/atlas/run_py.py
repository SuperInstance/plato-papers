import sys
import golden_addr as G
dirfile, cuts, outfile = sys.argv[1], int(sys.argv[2]), sys.argv[3]
rows = []
for ln in open(dirfile).read().strip().split('\n'):
    kind, x, y, z = ln.split()
    d = (int(x), int(y), int(z))
    rows.append(f"{kind} {x} {y} {z} {G.encode(d, cuts)}")
open(outfile, 'w').write('\n'.join(rows) + '\n')
print('wrote', len(rows))
