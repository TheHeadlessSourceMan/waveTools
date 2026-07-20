"""
A curve that triggers a callback when the curve value crosses a threshold.

Useful for things like alarms or automatic control systems.
"""
import typing
from curveBase import CurveBase,CurveTimeValue,CurveValueT
from rangeTools import Range
from curveTrigger import CurveTriggerFunction,callTriggerFunction


class RemapCurveThresholdTrigger(CurveBase[CurveValueT]):
    """
    A curve that triggers a callback when the curve value crosses a threshold.

    Useful for things like alarms or automatic control systems.
    """

    def __init__(self,
        curve:CurveBase[CurveValueT],
        triggerRange:Range[CurveValueT],
        triggerFunction:typing.Optional[CurveTriggerFunction]=None):
        """
        :value curve: The curve to mimic
        :value triggerRange: The range of values to trigger the callback
        """
        self.curve:CurveBase[CurveValueT]=curve
        self.triggerRange=triggerRange
        self.triggerFunction=triggerFunction

    def valueAt(self,t:CurveTimeValue)->CurveValueT:
        """
        Get the value of the curve at a given position
        with the side-effect of triggering a callback.
        """
        value=self.curve.valueAt(position)
        callTriggerFunction(self.triggerFunction,position,value,self)
        return value
