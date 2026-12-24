"""Shared camera numbers, and the projection the compositor uses to stand the crane in the 3D scene"""
import numpy as np
E_CAM = ((-.3, -17.0, 5.0), (0, 0, 6.2), 43)
CRANE = dict(x=.1, y=-1.5, w=11.4, z=-.55)          # card of 2184 x 1104: hook resting on the ground, tyres further back
PANEL = 4.0                                          # one square of the opened page
def project(p, cam, W=1080, H=1350, sensor=36.):
    loc, at, lens = (np.array(c, float) for c in cam); f = at - loc; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); d = np.asarray(p, float) - loc; k = float(lens) / sensor * W; z = d @ f; return np.array([W / 2 + k * (d @ r) / z, H / 2 - k * (d @ u) / z])
def crane_quad(cam, c=CRANE, **k):
    h = c['w'] * 1104 / 2184; return [project((c['x'] + sx * c['w'] / 2, c['y'], c['z'] + q * h), cam, **k) for sx, q in ((-1, 1), (1, 1), (1, 0), (-1, 0))]
