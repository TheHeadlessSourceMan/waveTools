"""
A curve that triggers a callback when the curve crosses a threshold
but does nor un-trigger until it crosses a thresholt, plus a deadband
to prevent rapid toggling.

Useful for things like alarms or automatic control systems.
"""
import typing
from curveBase import CurveBase,CurveTimeValue,CurveValueT
from curveTrigger import CurveTriggerFunction,callTriggerFunction


class CurveHysteresisTrigger(CurveBase[CurveValueT]):
    """
    A curve that triggers a callback when the curve crosses a threshold
    but does nor un-trigger until it crosses a thresholt, plus a deadband
    to prevent rapid toggling.

    Useful for things like alarms or automatic control systems.
    """

    def __init__(self,
        curve:CurveBase[CurveValueT],
        triggerLevel:CurveValueT,
        triggerDeadband:CurveValueT,
        invert:bool=False,
        triggerFunctionOn:typing.Optional[CurveTriggerFunction]=None,
        triggerFunctionOff:typing.Optional[CurveTriggerFunction]=None,
        triggerFunctionToggle:typing.Optional[CurveTriggerFunction]=None):
        """
        :value curve: The curve to mimic
        :value triggerLevel: The level at which to trigger the callback
        :value triggerDeadband: The deadband to prevent rapid toggling
        """
        self.curve:CurveBase[CurveValueT]=curve
        self.triggerLevel=triggerLevel
        self.triggerDeadband=triggerDeadband
        self.triggerFunctionOn=triggerFunctionOn
        self.triggerFunctionOff=triggerFunctionOff
        self.triggerFunctionToggle=triggerFunctionToggle
        self.invert=invert
        self.currentlyTriggered=False

    def valueAt(self,t:CurveTimeValue)->CurveValueT:
        """
        Get the value of the curve at a given position
        with the side-effect of triggering a callback.
        """
        value=self.curve.valueAt(position)
        if self.invert:
            if self.currentlyTriggered and value>self.triggerLevel+self.triggerDeadband:
                self.currentlyTriggered=False
                callTriggerFunction(self.triggerFunctionToggle,position,value,self)
                callTriggerFunction(self.triggerFunctionOff,position,value,self)
            elif not self.currentlyTriggered and value<self.triggerLevel-self.triggerDeadband:
                self.currentlyTriggered=True
                callTriggerFunction(self.triggerFunctionToggle,position,value,self)
                callTriggerFunction(self.triggerFunctionOn,position,value,self)
        else:
            if self.currentlyTriggered and value<self.triggerLevel-self.triggerDeadband:
                self.currentlyTriggered=False
                callTriggerFunction(self.triggerFunctionToggle,position,value,self)
                callTriggerFunction(self.triggerFunctionOff,position,value,self)
            elif not self.currentlyTriggered and value>self.triggerLevel+self.triggerDeadband:
                self.currentlyTriggered=True
                callTriggerFunction(self.triggerFunctionToggle,position,value,self)
                callTriggerFunction(self.triggerFunctionOn,position,value,self)
        return value
