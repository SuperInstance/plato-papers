import sys, random
import golden_addr as G
dirs = [tuple(int(x) for x in l.split()[1:]) for l in open('directions.txt')][:2000]
base = [G.encode(d, 20) for d in dirs]
# misuse A: skip the determinant sign fix
orig = G.oriented_weights
def no_sign(face, d):
    p1, p2, p3 = face
    return [G.dot_int(G.cross(p2, p3), d), G.dot_int(G.cross(p3, p1), d), G.dot_int(G.cross(p1, p2), d)]
G.oriented_weights = no_sign
def find_face_nosign(d):
    for f, face in enumerate(G.FACES):
        w = no_sign(face, d)
        if all(G.zsgn(x) >= 0 for x in w): return f, w
    # direction outside all faces under the unsigned test: fall back to the first face, so the result is wrong
    return 0, no_sign(G.FACES[0], d)
G.find_face = find_face_nosign
wrong = 0; nofit = 0
for d, b in zip(dirs, base):
    try:
        if G.encode(d, 20) != b: wrong += 1
    except Exception: nofit += 1
print('misuse A (no determinant sign) changed', wrong, 'of', len(dirs), 'addresses')
G.oriented_weights = orig; G.find_face = G.find_face
import importlib; importlib.reload(G)
# misuse B: decoder with the middle child corners in the wrong order (child k = mid of edge (k, next))
bad = 0
random.seed(3)
for _ in range(300):
    n = 12; f = random.randrange(60); digs = [random.randrange(4) for _ in range(n)]
    addr = n*2**59 + f*4**n + sum(g*4**(n-1-k) for k, g in enumerate(digs))
    phi = (1+5**0.5)/2
    corners = [[c[0]+c[1]*phi for c in v] for v in G.FACES[f]]
    for g in digs:
        if g < 3:
            i = g
            corners = [corners[k] if k == i else [(corners[i][c]+corners[k][c])/2 for c in range(3)] for k in range(3)]
        else:
            # wrong convention: child k = midpoint of edge (k, k+1 mod 3)
            corners = [[(corners[k][c]+corners[(k+1) % 3][c])/2 for c in range(3)] for k in range(3)]
    cen = [sum(corners[k][c] for k in range(3))/3 for c in range(3)]
    d = tuple(int(round(x*2**40)) for x in cen)
    if G.encode(d, n) != addr: bad += 1
print('misuse B (other middle-child order) failed round trip', bad, 'of 300 at level 12')
