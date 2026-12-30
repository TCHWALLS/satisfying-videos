"""Pack a Model into the compact JSON the web viewer draws with instancing."""
import base64, numpy as np
def quat(R):
    m = R; t = np.trace(m)
    if t > 0: s = np.sqrt(t+1)*2; return [(m[2,1]-m[1,2])/s, (m[0,2]-m[2,0])/s, (m[1,0]-m[0,1])/s, .25*s]
    i = int(np.argmax(np.diag(m))); j, k = (i+1) % 3, (i+2) % 3; s = np.sqrt(max(1e-12, 1+m[i,i]-m[j,j]-m[k,k]))*2; q = [0]*4
    q[i] = .25*s; q[3] = (m[k,j]-m[j,k])/s; q[j] = (m[j,i]+m[i,j])/s; q[k] = (m[k,i]+m[i,k])/s; return q
def pack(m):
    names = list(m.rig); P = np.array([b[0] for b in m.B]); lo, hi = P.min(0), P.max(0); sc = float((hi-lo).max())/65535
    n = len(m.B); mx = max(max(b[2]) for b in m.B)/65535
    p = np.round((P-lo)/sc).astype('<u2'); q = np.round(np.array([quat(b[1]) for b in m.B])*32767).astype('<i2'); s = np.maximum(1, np.round(np.array([b[2] for b in m.B])/mx)).astype('<u2')
    c = np.array([b[3] for b in m.B], 'u1'); f = np.array([(b[4] | b[5] << 2 | b[6] << 3, names.index(b[7])) for b in m.B], 'u1')
    raw = p.tobytes()+q.tobytes()+s.tobytes()+c.tobytes()+f.tobytes()
    return dict(name=m.name, n=n, lo=[round(float(x), 4) for x in lo], sc=sc, mx=mx, rig=[dict(name=k, **v) for k, v in m.rig.items()], data=base64.b64encode(raw).decode())
