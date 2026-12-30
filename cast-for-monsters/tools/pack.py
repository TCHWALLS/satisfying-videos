"""Pack a voxel model into the compact JSON the web viewer reads (8 bytes per face)."""
import base64, numpy as np
def pack(m, Q):
    A = np.column_stack([Q[:, 0], Q[:, 1], Q[:, 2], Q[:, 3] | (Q[:, 4]-1) << 3 | Q[:, 5] << 4, Q[:, 6], Q[:, 7]]).astype('u1')
    A = A[np.argsort(A[:, 5], kind='stable')]
    return dict(name=m.name, n=len(A), blocks=int((m.G > 0).sum()), size=m.size, lo=[int(v) for v in m.lo], pal=[[*c, int(g)] for c, g in m.pal[1:]], rig=[dict(name=p, **m.rig[p]) for p in m.parts], data=base64.b64encode(A.tobytes()).decode())
