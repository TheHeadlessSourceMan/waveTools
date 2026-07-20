"""
A curve that is the min/max of two curves
with optional smoothing to help blend the transistion between them
"""
import typing
import numpy as np
from curveValueT import CurveValueT
from curves.curveTime import CurveTimeValue
from .curveBase import CurveBase

class CurveMinMax(CurveBase[CurveValueT]):
    """
    A curve that is the min/max of two curves
    with optional smoothing to help blend the transistion between them
    """
    def __init__(self,curves:typing.Iterable[CurveBase],operation="max",smoothing:float=0.0):
        self.operation=operation.lower()[0:3]
        self.curves:typing.List[CurveBase[CurveValueT]]=[]
        self.curves.extend(curves)
        self.smoothing=smoothing

    def valueAt(self,t:CurveTimeValue)->CurveValueT:
        """
        get value at a particular time
        """
        values=np.array([c.valueAt(t) for c in self.curves])
        if self.operation=='min':
            return (np.sum(values)-np.sqrt(np.power(np.diff(values),2)+self.smoothing))/2
        return (np.sum(values)+np.sqrt(np.power(np.diff(values),2)+self.smoothing))/2
