"""
Wrap another curve and apply a modification to it
on demand.
"""
import typing

from curveValueT import CurveValueT
from curves.curveBase import CurveBase
from curves.curveTime import CurveTimeValue


class CurveModifier(CurveBase[CurveValueT]):
    """
    Wrap another curve and apply a modifier to it
    on demand.
    """

    def __init__(self,curve:CurveBase[CurveValueT]):
        """
        :value curve: The curve to base the modifier on
        """
        self.curve=curve

    @property
    def timeCost(self)->CurveTimeValue:
        """
        Get the time cost of applying the modifier to the curve.
        """
        return self.getTimeCost()

    def getTimeCost(self,
        fromTime:typing.Optional[CurveTimeValue]=None,
        toTime:typing.Optional[CurveTimeValue]=None
        )->CurveTimeValue:
        """
        Get the time cost of applying the modifier to the curve.
        
        :value fromTime: The starting time to calculate the cost from (inclusive)
            if not specified, will calculate from the beginning of the curve.
        :value toTime: The ending time to calculate the cost to (inclusive)
            if not specified, will calculate to the end of the curve.
        """
        _=fromTime,toTime
        return 0
