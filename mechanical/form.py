"""FANG V1 A01 master sections. All distances in mm, nose +Y, desk Z0."""
import numpy as np
from scipy.interpolate import PchipInterpolator

# station, half beam, crown, upper shoulder
STATIONS = np.array([
    [-59, 5,  9.0,  7.0], [-58, 10, 14.5, 8.1], [-55, 17.2, 21, 10.0],
    [-50, 23.5, 27.4, 12.5], [-43, 28.05, 32.5, 15.8],
    [-35, 30.35, 35.8, 18.9], [-26, 31, 37.6, 21.4],
    [-19, 30.82, 38, 22.65], [-10, 29.95, 37.35, 23.3],
    [0, 28.75, 35.65, 22.75], [12, 28.0, 32.7, 21.6],
    [25, 28.15, 29.25, 19.6], [36, 28.9, 26.1, 17.4],
    [46, 29, 23.0, 15.3], [52, 28.25, 21.3, 14.2],
    [56, 26.35, 20.2, 13.6], [58, 23.4, 19.6, 13.3], [59, 19, 19.25, 13.05]
])
section = PchipInterpolator(STATIONS[:,0], STATIONS[:,1:])
def top(y, u):
    w, h, s = section(y)
    r = abs(u)
    f = (1 - np.sqrt(1-.975*r*r))/(1-np.sqrt(.025))
    trough = 1.35*np.clip(y/28,0,1)*np.sin(np.pi*r)**2
    return float(h-(h-s)*f-trough)

def gap(y):
    return float(np.interp(y,[0,14,19,22,42,45,51,59],[1.3,1.4,4.0,4.85,4.85,4.2,1.45,1.3]))

WHEEL_Y, WHEEL_Z, WHEEL_R = 32.0, 20.5, 11.25
SCREWS = [(-16,-34), (16,-34), (-21,28), (21,28)]
BOARD = [(-11,58),(-22,49),(-24,41),(-24,19),(-21,14),(-21,-21),
         (-24,-25),(-24,-35),(-18,-40),(18,-40),(24,-35),(24,-25),
         (21,-21),(21,14),(24,19),(24,41),(22,49),(11,58)]
