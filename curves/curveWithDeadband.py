"""
Mimic a given curve, but with a deadband applied to the output values.
"""
import typing
from curveBase import CurveBase,CurveTimeValue,CurveValueT
from rangeTools import Range


DeadbandMode=typing.Literal["clipInside","clipOutside"]


class CurveWithDeadband(CurveBase[CurveValueT]):
    """
    Mimic the given curve, but with a deadband applied to the output values.
    """
    def __init__(self,
        curve:CurveBase[CurveValueT],
        deadband:Range[CurveValueT],
        deadbandValueLow:typing.Optional[CurveValueT]=None,
        deadbandValueHigh:typing.Optional[CurveValueT]=None,
        mode:DeadbandMode="clipInside"):
        """
        :value curve: The curve to mimic
        :value deadband: The range of values to apply the deadband to
        :value deadbandValueLow: The value to use for the low end of the deadband
            if not specified... same as high.
            If high is not specified either, same as the deadband low value.
        :value deadbandValueHigh: The value to use for the high end of the deadband
            if not specified... same as low.
            If high is not specified either, same as the deadband high value.
        :value mode: The mode to apply the deadband in.
            "clipInside" will clip values inside the deadband to the low or high value.
            "clipOutside" will clip values outside the deadband to the low or high value.
        """
        CurveBase.__init__(self)
        if deadbandValueLow is None:
            if deadbandValueHigh is None:
                deadbandValueLow=deadband.high
            else:
                deadbandValueLow=deadband.low
                deadbandValueHigh=deadband.high
        elif deadbandValueHigh is None:
            deadbandValueHigh=deadband.low
        self.curve:CurveBase[CurveValueT]=curve
        self.deadband=deadband
        self.deadbandValueLow=deadbandValueLow
        self.deadbandValueHigh=deadbandValueHigh
        self.mode=mode

    def valueAt(self,t:CurveTimeValue)->CurveValueT:
        """
        Get the value of the curve at a given position, with the deadband applied.
        """
        value=self.curve.valueAt(position)
        if self.mode=="clipInside":
            if value<self.deadband.low:
                return self.deadbandValueLow
            if value>self.deadband.high:
                return self.deadbandValueHigh
        elif self.mode=="clipOutside":
            if value>=self.deadband.high:
                return self.deadbandValueHigh
            if value<=self.deadband.low:
                return self.deadbandValueLow
        return value
