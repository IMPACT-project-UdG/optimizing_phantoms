import numpy as np
from scipy import optimize
from scipy.optimize import OptimizeResult
np.bool = np.bool_

def noop_min(fun, x0, args, **options):
    return OptimizeResult(x=x0, fun=fun(x0), success=True, nfev=1)

class MyTakeStep:
   def __init__(self, stepsize=10, stepratio=[1]): ## incluir un ratio de valores
       self.stepsize = stepsize
       self.stepratio = stepratio
       self.rng = np.random.default_rng()
   def __call__(self, x):
       s = self.stepsize
       for i in range(len(self.stepratio)):
           x[i] += self.rng.uniform(-s*self.stepratio[i], s*self.stepratio[i])
       #x[0] += self.rng.uniform(-4*s, 4*s) ## al incluir el ratio, puedo hacer que estas lineas se resuelvan con un solo bucle
       #x[1] += self.rng.uniform(-s, s)
       return x
   
class MyBounds(object):
    def __init__(self, xmax=[10000, 100, 10], xmin=[0,0,0] ):
        self.xmax = np.array(xmax)
        self.xmin = np.array(xmin)
    def __call__(self, **kwargs):
        x = kwargs["x_new"]
        tmax = bool(np.all(x <= self.xmax))
        tmin = bool(np.all(x >= self.xmin))
        return tmax and tmin