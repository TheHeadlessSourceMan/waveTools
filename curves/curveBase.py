"""
Common base class for all curves
"""
import typing
from abc import abstractmethod
from businessMud import Percent,PercentCompatible,asPercent
import numpy as np
from rangeTools import NumberLike
from .errors import NonDiscreteCurveException
if typing.TYPE_CHECKING:
    from .splineCurve import SplineCurve
    from .curveTime import CurveTimeValue

CurveCompatible=typing.Union[
    float,int,
    np.ndarray,
    "CurveBase[CurveCompatible]",
    typing.Iterable["CurveCompatible"]]

def asCurve(curve:CurveCompatible
    )->"CurveBase[typing.Any]":
    """
    Create a curve from the data given.

    If it is already a curve, return it.
    Otherwise, create a DiscretePointCurve
    to wrap it.
    """
    if isinstance(curve,CurveBase):
        return curve
    from .discretePointCurve import DiscretePointCurve
    return DiscretePointCurve(curve)


CurveValueT=typing.TypeVar("CurveValueT",bound=NumberLike)
class CurveBase(typing.Generic[CurveValueT]):
    """
    Common base class for all curves
    """
    def __init__(self):
        self.start=0
        self.end=float("Inf")

    @property
    def length(self)->CurveTimeValue:
        """
        how long the timespan of the curve is
        """
        if not self.isDiscrete:
            return float('Inf')
        return self.end-self.start
    @length.setter
    def length(self,length:CurveTimeValue):
        self.end=self.start+length

    @property
    def timeShift(self)->CurveTimeValue:
        """
        End time of the curve
        """
        return 0

    @property
    def isDiscrete(self)->bool:
        """
        Is this curve limited to
        a discrete range of time
        """
        return self.start!=float("-Inf") \
            and self.end!=float("Inf")

    @property
    def stdev(self)->CurveValueT:
        """
        Standard deviation
        """
        return np.std(self.samples())

    @property
    def mean(self)->CurveValueT:
        """
        Arithmatic mean
        """
        return np.mean(self.samples())

    @property
    def cov(self)->Percent:
        """
        Coeffiencent of Variation
        """
        return Percent(self.mean/self.stdev)

    def correlate(self,other:CurveCompatible)->float:
        """
        Compare with another curve and return an r-squared value
        """
        return np.correlate(self.samples(),asCurve(other).samples())

    def compare(self,other:CurveCompatible)->float:
        """
        Compare with another curve and return an r-squared value
        """
        return self.correlate(other)
    def rSquared(self,other:CurveCompatible)->float:
        """
        Compare with another curve and return an r-squared value
        """
        return self.correlate(other)

    @abstractmethod
    def valueAt(self,t:CurveTimeValue)->CurveValueT:
        """
        Get value at a given point
        """
    def at(self,t:CurveTimeValue)->CurveValueT:
        """
        Get value at a given point
        """
        return self.valueAt(t)

    def samples(self,
        start:typing.Optional[CurveTimeValue]=None,
        stop:typing.Optional[CurveTimeValue]=None,
        step:CurveTimeValue=1
        )->np.ndarray:
        """
        Get a block of samples
        """
        if start is None:
            if self.start==float('-Inf'):
                raise NonDiscreteCurveException('Cannot calculate all points of an infinite curve. (Need to specify a start for this to work)') # noqa: E501 # pylint: disable=line-too-long
            start=self.start+self.timeShift
        if stop is None:
            if self.end==float('Inf'):
                raise NonDiscreteCurveException('Cannot calculate all points of an infinite curve. (Need to specify an end for this to work)') # noqa: E501 # pylint: disable=line-too-long
            stop=self.end+self.timeShift
        return np.array(
            self.at(position) for position in range(start,stop,step))

    def __gititem__(self,idx:CurveTimeValue)->CurveValueT:
        """
        Access like an array of values
        """
        return self.valueAt(idx)

    def __iter__(self)->typing.Iterable[CurveValueT]:
        if not self.isDiscrete:
            raise NonDiscreteCurveException("It is a bad idea to iterate over an infinite curve") # noqa: E501 # pylint: disable=line-too-long
        return iter(self.at(position) for position in range(self.end))

    def __len__(self)->CurveTimeValue:
        if not self.isDiscrete:
            raise NonDiscreteCurveException("This curve is infinite") # noqa: E501 # pylint: disable=line-too-long
        return self.length

    @property
    def min(self)->CurveValueT:
        """
        The minimum value
        """
        return np.min(self.samples())

    @property
    def max(self)->CurveValueT:
        """
        The maximum value
        """
        return np.max(self.samples())

    @property
    def valueRange(self)->typing.Tuple[CurveValueT,CurveValueT]:
        """
        The range of values (min,max)
        """
        return self.min,self.max

    @property
    def rangeAmount(self)->CurveValueT:
        """
        The spread amount of the value range
        """
        return self.max-self.min

    def toSpline(self,
        percentError:PercentCompatible=0.80
        )->"SplineCurve[CurveValueT]":
        """
        Convert to a spline curve

        Used as a standard fallback for math operations
        """
        percentError=asPercent(percentError)
        from scipy.interpolate import UnivariateSpline
        from .splineCurve import SplineCurve
        if isinstance(self,SplineCurve):
            return self
        # convert from percent error to S
        x=np.array(range(len(self.samples())))
        allowedDeviation=percentError*self.rangeAmount
        s=len(self.samples())*(allowedDeviation**2)
        # create the spline
        spline=UnivariateSpline(x,self.samples(),s=s)
        return SplineCurve[CurveValueT](spline)
