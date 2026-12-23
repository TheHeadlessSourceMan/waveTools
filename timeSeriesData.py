
"""
A time series data structure that stores a sequence of values.
"""
import typing
from dateTools import (
    DateTime, TimeDeltaCompatible,TimeDelta,asTimeDelta,
    DateTimeCompatible,asDateTime,
    DateRange)
from waveTools.curves.discretePointCurve import (
    DiscretePointCurve,CurveValueT)


class TimeSeriesData( # type: ignore
    DiscretePointCurve[CurveValueT]):
    """
    A time series data structure that stores a sequence of values.
    """
    def __init__(self, # type: ignore
        data:typing.Iterable[CurveValueT],
        startTime:DateTimeCompatible,
        period:typing.Optional[TimeDeltaCompatible]=None,
        endTime:typing.Optional[DateTimeCompatible]=None):
        """ """
        DiscretePointCurve.__init__(self,data) # type: ignore
        startTime=asDateTime(startTime)
        if endTime is None:
            if period is None:
                raise ValueError("Either endTime or period must be specified")
            endTime=startTime+asTimeDelta(period)
        if period is not None:
            raise ValueError("Cannot specify both period and endTime")
        self.dateRange=DateRange((startTime,endTime))
        self._data=list(data)

    def getWaveSection(self,
        startDate:typing.Optional[DateTimeCompatible]=None,
        endDate:typing.Optional[DateTimeCompatible]=None
        )->typing.Iterable[CurveValueT]:
        """
        Given a wave where each point is a day of the year,
        yield only the section between startDate and endDate.
        """
        if startDate is None:
            startIdx=0
        else:
            startDate=asDateTime(startDate)
            startIdx=startDate.dayOfYear
        if endDate is None:
            endIdx=-1
        else:
            endDate=asDateTime(endDate)
            endIdx=endDate.dayOfYear
        for i,v in enumerate(self._data):
            if i<startIdx:
                continue
            if endIdx>0 and i>=endIdx:
                break
            yield v

    @property
    def startTime(self)->DateTime:
        """
        Get the start time of the time series.

        Returns: The start time of the time series.
        """
        return self.dateRange.startTime

    @property
    def endTime(self)->DateTime:
        """
        Get the end time of the time series.

        Returns: The end time of the time series.
        """
        return self.dateRange.endTime

    @property
    def duration(self)->TimeDelta:
        """
        Get the duration of the time series.

        Returns: The duration of the time series.
        """
        return self.dateRange.duration

    @property
    def period(self)->TimeDelta:
        """
        Get the period of the time series.
        Aka, the time interval between consecutive data points.

        Returns: The period of the time series.
        """
        return self.duration/len(self._data) # type: ignore
    @property
    def frequency(self)->float:
        """
        Get the frequency of the time series.

        Returns: The frequency(in hz) of the time series.
        """
        return 1/self.period.totalSeconds

    def __getitem__(self, # type: ignore
        index:typing.Union[int,DateTimeCompatible]
        )->CurveValueT:
        """
        Get the value at the specified index or date-time.
        """
        if isinstance(index,int):
            return self._data[index]
        index=asDateTime(index)
        index=(index-self.dateRange.start)//self.period
        return self._data[index]

    def __len__(self)->int:
        return len(self._data)

    def __iter__(self
        )->typing.Iterable[CurveValueT]:
        return iter(self._data)


class AnnualData(TimeSeriesData[CurveValueT]):
    """
    A shorthand time series data structure specifically for annual data.
    """
    def __init__(self, # type: ignore
        data:typing.Iterable[CurveValueT],
        startTime:DateTimeCompatible):
        TimeSeriesData.__init__( # type: ignore
            self,data,startTime,period=asTimeDelta("1Y"))
