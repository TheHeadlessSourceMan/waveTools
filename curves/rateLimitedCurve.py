"""
Apply a rate limit to an existing curve.

This helps to prevent rapid changes in the curve, which can
damage equipment or cause instability in control systems.

It also has a timeCost property that can be used to determine
how much time limiting the curve will add to the system, which
is useful for scheduling and optimization.
"""
import typing
from curveBase import CurveBase,CurveTimeValue,CurveTimeValueT,CurveValueT
from curveModifier import CurveModifier


class Rate(typing.Generic[CurveValueT,CurveTimeValueT]):
    """
    A rate of change, in units per second.
    """
    def __init__(self,value:CurveValueT,timeInterval:CurveTimeValueT):
        self.value=value
        self.timeInterval=timeInterval

    @property
    def unitsPerSecond(self)->CurveValueT:
        """
        The rate of change in units per second.
        """
        return self.value/self.timeInterval


class RateLimitedCurve(CurveModifier[CurveValueT]):
    """
    Apply a rate limit to an existing curve.

    This helps to prevent rapid changes in the curve, which can
    damage equipment or cause instability in control systems.

    It also has a timeCost property that can be used to determine
    how much time limiting the curve will add to the system, which
    is useful for scheduling and optimization.
    """

    def __init__(self,curve:CurveBase[CurveValueT],maxRate:Rate[CurveValueT,CurveTimeValue]):
        """
        :value curve: The curve to mimic
        :value maxRate: The maximum rate of change allowed (units per second)
        """
        CurveModifier.__init__(self,curve)
        self.maxRate=maxRate

    def valueAt(self,t:CurveTimeValue)->CurveValueT:
        """
        Get the value of the curve at a given position, with the rate limit applied.
        """
        if position==0:
            return self.curve.valueAt(position)
        prevValue=self.valueAt(position-1)
        targetValue=self.curve.valueAt(position)
        delta=targetValue-prevValue
        if abs(delta)>self.maxRate:
            delta=self.maxRate if delta>0 else -self.maxRate
        return prevValue+delta

    def getTimeCost(self,
            fromTime:typing.Optional[CurveTimeValue]=None,
            toTime:typing.Optional[CurveTimeValue]=None
            )->CurveTimeValue:
        """
        Get the time cost of applying the rate limit to the curve.
        
        :value fromTime: The starting time to calculate the cost from (inclusive)
            if not specified, will calculate from the beginning of the curve.
        :value toTime: The ending time to calculate the cost to (inclusive)
            if not specified, will calculate to the end of the curve.
        """
        if fromTime is None:
            fromTime=self.start
        if toTime is None:
            toTime=self.end
        timeCost=CurveTimeValue(0)
        prevValue=self.valueAt(fromTime)
        for position in range(fromTime+1,toTime+1):
            value=self.valueAt(position)
            delta=abs(value-prevValue)
            if delta>self.maxRate:
                timeCost+=(delta-self.maxRate)/self.maxRate.unitsPerSecond
            prevValue=value
        return timeCost
