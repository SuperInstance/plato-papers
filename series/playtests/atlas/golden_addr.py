# Address of an integer direction on the golden triangle grid, exact, from the paper's text.
import json, sys
TABLE = '../../experiments/golden_tables.json'

def zmul(x, y):
    a, b = x; c, d = y
    return (a*c + b*d, a*d + b*c + b*d)          # phi^2 = phi + 1
def zadd(x, y): return (x[0]+y[0], x[1]+y[1])
def zsub(x, y): return (x[0]-y[0], x[1]-y[1])

def zsgn(x):
    # Lemma 1: sign of a + b*phi, using t = 2a + b and t^2 against 5 b^2
    a, b = x
    t = 2*a + b
    if t >= 0 and b >= 0:
        return 0 if (t == 0 and b == 0) else 1
    if t <= 0 and b <= 0:
        return -1
    if t*t > 5*b*b:
        return 1 if t > 0 else -1
    return 1 if b > 0 else -1

def cross(p, q):
    return (zsub(zmul(p[1], q[2]), zmul(p[2], q[1])),
            zsub(zmul(p[2], q[0]), zmul(p[0], q[2])),
            zsub(zmul(p[0], q[1]), zmul(p[1], q[0])))

def dot_int(p, d):
    s = (0, 0)
    for c in range(3):
        s = zadd(s, zmul(p[c], (d[c], 0)))
    return s

def load(path=TABLE):
    T = json.load(open(path))
    peaks = [tuple(tuple(x) for x in v) for v in T['peaks']]
    corners = [tuple(tuple(x) for x in v) for v in T['corners']]
    # added after the play test: the paper had not said that peaks are taken 10 times and corners 11 times
    peaks = [tuple((10*a, 10*b) for a, b in v) for v in peaks]
    corners = [tuple((11*a, 11*b) for a, b in v) for v in corners]
    faces = []
    for t in T['triangles']:                     # (peak index, corner index, corner index)
        faces.append((peaks[t[0]], corners[t[1]], corners[t[2]]))
    return faces

FACES = load()

def oriented_weights(face, d):
    p1, p2, p3 = face
    w = [dot_int(cross(p2, p3), d), dot_int(cross(p3, p1), d), dot_int(cross(p1, p2), d)]
    # det = p1 . (p2 x p3); (p2 x p3) . p1 computed as a dot with a Z[phi] vector
    c = cross(p2, p3)
    det = (0, 0)
    for k in range(3):
        det = zadd(det, zmul(p1[k], c[k]))
    if zsgn(det) < 0:
        w = [(-x[0], -x[1]) for x in w]
    return w

def find_face(d):
    for f, face in enumerate(FACES):
        w = oriented_weights(face, d)
        if all(zsgn(x) >= 0 for x in w):          # zero counts as not negative; first face wins
            return f, w
    raise ValueError('no face')

def encode(d, n):
    f, w = find_face(d)
    digits = []
    for _ in range(n):
        S = zadd(zadd(w[0], w[1]), w[2])
        pick = None
        for i in range(3):
            if zsgn(zsub(zadd(w[i], w[i]), S)) >= 0:
                pick = i; break
        if pick is not None:
            new = []
            for k in range(3):
                two = zadd(w[k], w[k])
                new.append(zsub(two, S) if k == pick else two)
            digits.append(pick)
        else:
            new = [zsub(S, zadd(w[k], w[k])) for k in range(3)]
            digits.append(3)
        w = new
    addr = f
    for g in digits:
        addr = addr*4 + g                         # face * 4^n + digits, first cut most significant
    return n*2**59 + addr

def decode(addr):
    n = addr >> 59
    rest = addr & (2**59 - 1)
    digits = [(rest >> (2*(n-1-k))) & 3 for k in range(n)]
    f = rest >> (2*n)
    p = [[float(c[0]) + float(c[1])*((1+5**0.5)/2) for c in v] for v in FACES[f]]
    corners = [list(v) for v in p]
    for g in digits:
        if g < 3:
            i = g
            corners = [corners[k] if k == i else [(corners[i][c] + corners[k][c])/2 for c in range(3)] for k in range(3)]
        else:
            corners = [[(corners[j][c] + corners[l][c])/2 for c in range(3)] for (j, l) in ((1, 2), (0, 2), (0, 1))]
    cen = [sum(corners[k][c] for k in range(3))/3 for c in range(3)]
    return cen

if __name__ == '__main__':
    print(encode((3, -1, 2), 4), 'expect 2305843009213696790')
    print(find_face((3, -1, 2)))
