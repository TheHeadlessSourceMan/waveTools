"""
Dealing with curve time units
"""
import typing


CurveTimeValue=float
CurveTimeValueT=typing.TypeVar("CurveTimeValueT",bound=CurveTimeValue)

def asSeconds[CurveTimeValueT](curveTimeValue:CurveTimeValueT)->float:
    """
    Convert a curve time value to seconds
    """
    return curveTimeValue
