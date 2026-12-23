"""
A curve that changes in discrete steps rather than continuously
"""
import typing
from curves.curveTime import CurveTimeValue
from .curveBase import CurveBase,CurveValueT


class StepChangeCurve(CurveBase[CurveValueT]):
    """
    A curve that changes in discrete steps rather than continuously
    """
    def __init__(self,
        steps:typing.Iterable[typing.Tuple[int,CurveValueT]]):
        """
        :param steps: an iterable of (time, curve value) tuples
        representing the discrete steps
        """
        CurveBase.__init__(self) # type: ignore
        self.steps=list(steps)

    def valueAt(self,t:CurveTimeValue)->CurveValueT:
        """
        Get the curve value at a specific time
        """
        for stepTime,stepValue in reversed(self.steps):
            if t>=stepTime:
                return stepValue
        return self.steps[-1][1]
