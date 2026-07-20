"""
ChatGPT-generated shenanigans to store timeseries data in
a database, based upon wavelet decomposition
"""
from typing import List, Tuple
import datetime
from sqlalchemy import create_engine, Column, Integer, PickleType, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import pywt

Base = declarative_base()

class WaveletType(Base):
    __tablename__ = 'wavelet_types'
    id = Column(Integer, primary_key=True)
    type = Column(String)
    name = Column(String)

class WaveletCoeff(Base):
    __tablename__ = 'wavelet_coeffs'
    id = Column(Integer, primary_key=True)
    level = Column(Integer)
    coefficient = Column(PickleType)
    wavelet_type_id = Column(Integer, ForeignKey('wavelet_types.id'))
    start = Column(Integer) 
    end = Column(Integer)  
    frequency_range = Column(String)

class Wavelet:
    """
    ChatGPT-generated shenanigans to store timeseries data in
    a database, based upon wavelet decomposition
    """
    def __init__(self, database_uri: str, wavelet_type:str, name:str):
        self.engine = create_engine(database_uri)
        self.Session = sessionmaker(bind=self.engine)
        if not self.engine.dialect.has_table(self.engine, 'wavelet_types'):
            Base.metadata.create_all(self.engine)
        
        session = self.Session()
        existing_wavelet_type = session.query(WaveletType).filter(WaveletType.type==wavelet_type, 
                                                                 WaveletType.name==name).first()
        if not existing_wavelet_type:
            new_wavelet_type = WaveletType(type=wavelet_type, name=name)
            session.add(new_wavelet_type)
            session.commit()
            self.wavelet_type_id = new_wavelet_type.id
        else:
            self.wavelet_type_id = existing_wavelet_type.id
        session.close()

    def decompose_and_store(self, signal: List[float], level: int, time_interval: Tuple[int,int], frequency_range:str):
        coeffs = pywt.wavedec(signal, self.wavelet_name, level=level)
        start, end = time_interval
        start_unix = int(datetime.datetime.strptime(start, "%Y-%m-%d %H:%M:%S").timestamp())
        end_unix = int(datetime.datetime.strptime(end, "%Y-%m-%d %H:%M:%S").timestamp())
        session = self.Session()
        for i, c in enumerate(coeffs):
            coeff = WaveletCoeff(level=i, coefficient=c, wavelet_type_id=self.wavelet_type_id, start=start_unix, end=end_unix, frequency_range=frequency_range)
            session.add(coeff)
            session.commit()
            session.close()

    def retrieve_for_time_window(self, start_time: int, end_time: int) -> List:
        session = self.Session()
        coeffs = session.query(WaveletCoeff).filter(WaveletCoeff.wavelet_type_id==self.wavelet_type_id,
                                                WaveletCoeff.start >= start_time,
                                                WaveletCoeff.end <= end_time).all()
        session.close()
        coeffs_values = [c.coefficient for c in coeffs]
        return coeffs_values

    def append_data(self, timestamp: int, new_data: List[float]):
        session = self.Session()
        # retrieve the latest coefficient from the database
        latest_coeff = session.query(WaveletCoeff).filter(WaveletCoeff.wavelet_type_id==self.wavelet_type_id,
                                                        WaveletCoeff.end == timestamp).first()
        updated_coeff = pywt.update(latest_coeff.coefficient, new_data, self.wavelet_type)
        latest_coeff.coefficient = updated_coeff
        latest_coeff.end = timestamp
        session.commit()
        session.close()
        
    def retrieve_for_frequency_window(self, start_time: int, end_time: int, frequency_start:float, frequency_end:float) -> List:
        session = self.Session()
        coeffs = session.query(WaveletCoeff).filter(WaveletCoeff.wavelet_type_id==self.wavelet_type_id,
                                                WaveletCoeff.start >= start_time,
                                                WaveletCoeff.end <= end_time,
                                                WaveletCoeff.frequency_range.between(frequency_start,frequency_end)).all()
        session.close()
        coeffs_values = [c.coefficient for c in coeffs]
        return coeffs_values
