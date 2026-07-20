"""
Tools for ramping from one value to another.
"""
import typing
import numpy as np


def linearRamp(
    start:float,
    end:float,
    duration:typing.Optional[float]=None,
    rate:typing.Optional[float]=None
)->np.ndarray:
    """
    Get a linear ramp from start to end.

    You can specify either the duration of the ramp, or the rate of change.
    """
    if duration is not None and rate is not None:
        raise ValueError("You can only specify one of duration or rate")
    if duration is None and rate is None:
        raise ValueError("You must specify either duration or rate")
    if duration is not None:
        rate=(end-start)/duration
    numSteps=int(abs(end-start)/rate) # type: ignore
    return np.linspace(start,end,numSteps)

def sigmoidRamp(
    startValue:float,
    endValue:float,
    duration:typing.Optional[float]=None,
    easeInDuration:typing.Optional[float]=None,
    easeOutDuration:typing.Optional[float]=None
    )->np.ndarray:
    """
    Get a sigmoid / "easy-ease" style ramp from start to end.
    """
    if duration is None:
        raise ValueError("You must specify a duration for a sigmoid ramp")
    numSteps=int(duration*100) # type: ignore
    easeInSteps=int(easeInDuration*100) if easeInDuration is not None else 0
    easeOutSteps=int(easeOutDuration*100) if easeOutDuration is not None else 0
    easeIn=np.linspace(0,1,easeInSteps) if easeInSteps > 0 else np.array([])
    easeOut=np.linspace(1,0,easeOutSteps) if easeOutSteps > 0 else np.array([])
    middle=np.ones(numSteps-easeInSteps-easeOutSteps)
    return np.concatenate([easeIn,middle,easeOut])*(endValue-startValue)+startValue

