"""Exact finite compilation checks; numerical phase witnesses only where marked."""
import itertools as it
import json
from pathlib import Path
import numpy as np

def rank(a):
    a=a.copy(); r=0
    for c in range(a.shape[1]):
        candidates=np.flatnonzero(a[r:,c])
        if len(candidates):
            j=r+int(candidates[0]); a[[r,j]]=a[[j,r]]
            for i in range(a.shape[0]):
                if i!=r and a[i,c]: a[i]^=a[r]
            r+=1
        if r==a.shape[0]: break
    return r

matrices=states=skipped_pairs=coherences=0
max_phase_error=0.
for n in range(1,5):
  for m in range(1,min(n,3)+1):
    for entries in it.product(range(2),repeat=m*n):
      a=np.array(entries,dtype=np.int64).reshape(m,n)
      if rank(a)!=m: continue
      active=np.flatnonzero(np.any(a,axis=0)); N=len(active)
      k=2**(N-m); matrices+=1
      xs=np.array(list(it.product(range(2),repeat=n)),dtype=np.int64)
      outputs=[]
      for x in xs:
        y=np.zeros(m,dtype=np.int64); queries=work=0
        for i in active:
          col=a[:,i]; pivot=int(np.flatnonzero(col)[0])
          other=[int(j) for j in np.flatnonzero(col) if j!=pivot]
          # W^-1 (W involutory), named query, W. Count every fanout gate.
          for j in other: y[j]^=y[pivot]; work+=1
          y[pivot]^=x[i]; queries+=1
          for j in other: y[j]^=y[pivot]; work+=1
        expected=(a@x)%2
        assert np.array_equal(y,expected)
        assert queries==N and work==2*(int(a.sum())-N)
        # Literal compute-measure-uncompute; classical copy s stays available.
        z=x[active].copy(); w=(a[:,active]@z)%2; s=w.copy()
        w^=(a[:,active]@z)%2; z^=x[active]
        assert not np.any(w) and not np.any(z) and np.array_equal(s,expected)
        outputs.append(tuple(y)); states+=1
        for i in active:
          alt=x.copy(); alt[i]^=1
          assert not np.array_equal((a@alt)%2,expected)
          skipped_pairs+=1
      # Matrix-unit equality of induced coherent instrument: all garbage zero,
      # environment/output labels coincide iff the syndromes coincide.
      for ix,jx in it.product(range(len(xs)),repeat=2):
        coherent_same=outputs[ix]==outputs[jx]
        target_same=np.array_equal((a@xs[ix])%2,(a@xs[jx])%2)
        assert coherent_same==target_same
        coherences+=1
      # Fix inactive coordinates to zero to get exactly k states per fiber.
      inactive=[i for i in range(n) if i not in active]
      fiber=[j for j,x in enumerate(xs) if not np.any((a@x)%2) and not any(x[i] for i in inactive)]
      assert len(fiber)==k
      # Fourier-phase states are orthonormal and have identical dephasing.
      V=np.exp(2j*np.pi*np.outer(np.arange(k),np.arange(k))/k)/np.sqrt(k)
      max_phase_error=max(max_phase_error,float(np.max(np.abs(V.conj().T@V-np.eye(k)))))
      for j in range(k):
        rho=np.outer(V[:,j],V[:,j].conj())
        assert np.allclose(np.diag(rho),np.ones(k)/k)
        err=np.linalg.eigvalsh(rho-np.eye(k)/k)
        assert abs(np.abs(err).sum()-2*(1-1/k))<1e-10

out={'status':'PASS','full_row_rank_matrices':matrices,'basis_compilation_and_uncompute_checks':states,'active_bit_sensitivity_witnesses':skipped_pairs,'matrix_unit_coherence_checks':coherences,'max_fourier_orthogonality_error':max_phase_error,'bounds':'n=1..4; m=1..min(n,3); all full row rank binary matrices','arithmetic':'Exact integer bit arithmetic for circuits, counts, rank, matrix-unit identities; complex floating point only for Fourier-phase recovery witnesses. General optimality and adaptive lower bound are analytic.','numpy':np.__version__}
Path(__file__).with_name('verification_results.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out,indent=2))
