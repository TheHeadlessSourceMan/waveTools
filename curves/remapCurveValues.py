"""
Remap curve values to a new range.
"""
import typing
from curveBase import CurveBase,CurveTimeValue,CurveValueT
from curveModifier import CurveModifier
from rangeTools import Range


class RemapCurveValues(CurveModifier[CurveValueT]):
    """
    Remap curve values to a new range.
    """

    def __init__(self,
        curve:CurveBase[CurveValueT],
        inputRange:Range[CurveValueT],
        outputRange:Range[CurveValueT]):
        """
        :value curve: The curve to mimic
        :value inputRange: The range of values to remap from
        :value outputRange: The range of values to remap to
        """
        CurveModifier.__init__(self,curve)
        self.inputRange=inputRange
        self.outputRange=outputRange

    def valueAt(self,t:CurveTimeValue)->CurveValueT:
        """
        Get the value of the curve at a given position, with the remapping applied.
        """
        value=self.curve.valueAt(position)
        if value<self.inputRange.low:
            return self.outputRange.low
        if value>self.inputRange.high:
            return self.outputRange.high
        inputSpan=self.inputRange.high-self.inputRange.low
        outputSpan=self.outputRange.high-self.outputRange.low
        valueScaled=(value-self.inputRange.low)/inputSpan
        return self.outputRange.low+valueScaled*outputSpan
