from sqlalchemy import Column, Integer, String, Float, ForeignKey, TIMESTAMP
from sqlalchemy.orm import relationship
from models.database import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True)
    first_name = Column(String(50))
    last_name = Column(String(50))
    middle_name = Column(String(50))
    email = Column(String(100), unique=True, nullable=False)

    devices = relationship("Device", back_populates="user")


class Location(Base):
    __tablename__ = "locations"

    location_id = Column(Integer, primary_key=True)
    location_name = Column(String(100))
    location_type = Column(String(50))

    devices = relationship("Device", back_populates="location")


class Device(Base):
    __tablename__ = "devices"

    device_id = Column(Integer, primary_key=True)
    device_name = Column(String(100))
    ip_address = Column(String(45))
    status = Column(String(20))

    user_id = Column(Integer, ForeignKey("users.user_id"))
    location_id = Column(Integer, ForeignKey("locations.location_id"))

    user = relationship("User", back_populates="devices")
    location = relationship("Location", back_populates="devices")
    sensors = relationship("Sensor", back_populates="device")


class Sensor(Base):
    __tablename__ = "sensors"

    sensor_id = Column(Integer, primary_key=True)
    sensor_name = Column(String(100))
    sensor_type = Column(String(50))
    unit = Column(String(20))
    status = Column(String(20))

    # Параметри для стратегії перевірки вимірювань
    min_threshold = Column(Float, nullable=True)
    max_threshold = Column(Float, nullable=True)
    alert_strategy = Column(String(20), nullable=False, default="none", server_default="none")

    device_id = Column(Integer, ForeignKey("devices.device_id"))

    device = relationship("Device", back_populates="sensors")
    measurements = relationship("Measurement", back_populates="sensor")


class Measurement(Base):
    __tablename__ = "measurements"

    measurement_id = Column(Integer, primary_key=True)
    value = Column(Float, nullable=False)
    measurement_time = Column(TIMESTAMP, default=datetime.utcnow)

    sensor_id = Column(Integer, ForeignKey("sensors.sensor_id"))

    sensor = relationship("Sensor", back_populates="measurements")
    messages = relationship("Message", back_populates="measurement")


class Message(Base):
    __tablename__ = "messages"

    message_id = Column(Integer, primary_key=True)
    message_type = Column(String(50))
    message_time = Column(TIMESTAMP, default=datetime.utcnow)
    threshold_value = Column(Float)

    measurement_id = Column(Integer, ForeignKey("measurements.measurement_id"))

    measurement = relationship("Measurement", back_populates="messages")