"""
A curve that implemenets hysteresis on directorn change.
"""
from curveModifier import CurveModifier
from curveValueT import CurveValueT
from curves.curveBase import CurveBase


class CurveHyseresisOnDirectionChange(CurveModifier[CurveValueT]):
    """
    A curve that implemenets hysteresis on directorn change.
    """
    def __init__(self,
        curve:CurveBase[CurveValueT],
        hysteresisAmount:CurveValueT):
        """
        :value curve: The curve to mimic
        :value hysteresisAmount: The amount of hysteresis to apply on direction change
        """
        CurveModifier.__init__(self,curve)
        self.hysteresisAmount=hysteresisAmount

    def valueAt(self,t:CurveTimeValue)->CurveValueT:
        """
        Get the value of the curve at a given position,
        with hysteresis applied.
        """
        value=self.curve.valueAt(t)
        if not hasattr(self,"lastValue"):
            self.lastValue=value
            return value
        if value>self.lastValue+self.hysteresisAmount:
            self.lastValue=value
            return value
        if value<self.lastValue-self.hysteresisAmount:
            self.lastValue=value
            return value
        return self.lastValue
    
    def getTimeCost(self,
        fromTime:float=None,
        toTime:float=None
        )->float:
        """
        Get the time cost of applying the modifier to the curve.
        
        :value fromTime: The starting time to calculate the cost from (inclusive)
            if not specified, will calculate from the beginning of the curve.
        :value toTime: The ending time to calculate the cost to (inclusive)
            if not specified, will calculate to the end of the curve.
        """
        for v in self.valueAt(t) for t in range(int(fromTime or 0),int(toTime or self.curve.endTime)):
            if v!=self.curve.valueAt(t):
                self.timeShift+=1
        return self.timeShift
CurveHysteresis=CurveHyseresisOnDirectionChange
CurveStiction=CurveHyseresisOnDirectionChange
CurveBacklash=CurveHyseresisOnDirectionChange
Hysteresis=CurveHyseresisOnDirectionChange
Stiction=CurveHyseresisOnDirectionChange
Backlash=CurveHyseresisOnDirectionChange

