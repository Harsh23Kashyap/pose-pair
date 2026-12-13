from kernel import fit,errors,estimate
x=[0j,1+0j,1j,1+1j,2+0j,2j,2+2j,3+1j];y=[(1.2+.3j)*z+(.2-.1j) for z in x]
for method in ['ordinary','huber','trimmed']:
 m,d=estimate(method,x,y,list('abcdefgh'));assert max(errors(m,x,y))<1e-25
try:fit([0j,0j],[1j,2j]);raise AssertionError('degeneracy missed')
except ValueError:pass
noisy=y.copy();noisy[0]+=3j;noisy[1]-=3
m,d=estimate('trimmed',x,noisy,list('abcdefgh'));assert max(errors(m,x,y))<1e-25
print('Preflight exact3methods,degeneracy,grossoutliers passed; no cohort loaded')
