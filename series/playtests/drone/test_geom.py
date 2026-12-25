import sys
from rooms import *
rng=np.random.default_rng(1)
# room max radius (in v) and corners/walls
nb=[(i,j) for i in range(120) for j in range(i+1,120) if abs(G[i]@G[j]-phi/2)<1e-6]
walls=np.array([ (G[i]+G[j])/np.linalg.norm(G[i]+G[j]) for i,j in nb])
# corners of room of identity: lines equidistant from 1 and three neighbours
one=np.array([1.,0,0,0]); nbr=[g for g in G if abs(g@one-phi/2)<1e-6]
corners=[]
for tri in itertools.combinations(range(len(nbr)),3):
    A=np.array([one-nbr[t] for t in tri])
    _,_,Vt=np.linalg.svd(A); q=Vt[-1]
    if q@one<0: q=-q
    q=q/np.linalg.norm(q)
    d=G@q
    if abs(d.max()-q@one)<1e-9 and np.sum(np.abs(d-d.max())<1e-9)>=4: corners.append(q)
corners=np.unique(np.round(np.array(corners),9),axis=0)
print("neighbour pairs",len(nb),"wall pts",len(walls),"corners of room 1",len(corners))
# corners of all rooms
allc=np.concatenate([qmul(g[None,:],corners) for g in G])
allw=np.concatenate([qmul(g[None,:],walls) for g in G])
# room radius in v: max |log(g^-1 q)| over corners
rv=[np.linalg.norm(log1(qmul(qconj(np.array([1.,0,0,0])),c))) for c in corners]
print("max corner |v| (rad)", max(rv), "=> arc deg", np.degrees(max(rv)))
# check corners are not in closed-ball conflict: each corner nearest to 1 among G
np.save('corners.npy',allc); np.save('walls.npy',allw)
print(allc.shape, allw.shape)
