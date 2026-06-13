from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Enum, Text, Date
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base
import enum

class City(Base):
    __tablename__ = "cities"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)
    code = Column(String(10), unique=True, nullable=False)
    latitude = Column(Float)
    longitude = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    routes = relationship("Route", back_populates="city")
    stations = relationship("Station", back_populates="city")

class Route(Base):
    __tablename__ = "routes"
    
    id = Column(Integer, primary_key=True, index=True)
    city_id = Column(Integer, ForeignKey("cities.id"))
    name = Column(String(50), nullable=False)
    code = Column(String(20), unique=True, nullable=False)
    direction = Column(String(10), nullable=False)
    start_station = Column(String(100))
    end_station = Column(String(100))
    total_stations = Column(Integer)
    distance = Column(Float)
    status = Column(Enum("active", "inactive", "temporary"), default="active")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    city = relationship("City", back_populates="routes")
    stations = relationship("RouteStation", order_by="RouteStation.order", back_populates="route")
    vehicles = relationship("Vehicle", back_populates="route")
    schedules = relationship("Schedule", back_populates="route")
    announcements = relationship("Announcement", back_populates="route")

class Station(Base):
    __tablename__ = "stations"
    
    id = Column(Integer, primary_key=True, index=True)
    city_id = Column(Integer, ForeignKey("cities.id"))
    name = Column(String(100), nullable=False)
    code = Column(String(20), unique=True, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    address = Column(String(200))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    city = relationship("City", back_populates="stations")
    route_stations = relationship("RouteStation", back_populates="station")

class RouteStation(Base):
    __tablename__ = "route_stations"
    
    id = Column(Integer, primary_key=True, index=True)
    route_id = Column(Integer, ForeignKey("routes.id"))
    station_id = Column(Integer, ForeignKey("stations.id"))
    order = Column(Integer, nullable=False)
    distance_from_start = Column(Float)
    
    route = relationship("Route", back_populates="stations")
    station = relationship("Station", back_populates="route_stations")

class Vehicle(Base):
    __tablename__ = "vehicles"
    
    id = Column(Integer, primary_key=True, index=True)
    route_id = Column(Integer, ForeignKey("routes.id"))
    plate_number = Column(String(20), unique=True, nullable=False)
    latitude = Column(Float)
    longitude = Column(Float)
    current_station_id = Column(Integer, ForeignKey("stations.id"))
    next_station_id = Column(Integer, ForeignKey("stations.id"))
    speed = Column(Float)
    status = Column(Enum("running", "stopped", "offline"), default="running")
    updated_at = Column(DateTime, default=datetime.utcnow)
    
    route = relationship("Route", back_populates="vehicles")
    current_station = relationship("Station", foreign_keys=[current_station_id])
    next_station = relationship("Station", foreign_keys=[next_station_id])

class Schedule(Base):
    __tablename__ = "schedules"
    
    id = Column(Integer, primary_key=True, index=True)
    route_id = Column(Integer, ForeignKey("routes.id"))
    day_type = Column(Enum("weekday", "weekend", "holiday"), default="weekday")
    first_departure = Column(String(8), nullable=False)
    last_departure = Column(String(8), nullable=False)
    interval = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    route = relationship("Route", back_populates="schedules")

class Announcement(Base):
    __tablename__ = "announcements"
    
    id = Column(Integer, primary_key=True, index=True)
    route_id = Column(Integer, ForeignKey("routes.id"))
    city_id = Column(Integer, ForeignKey("cities.id"))
    title = Column(String(100), nullable=False)
    content = Column(Text, nullable=False)
    type = Column(Enum("temporary_route", "delay", "maintenance", "other"), default="other")
    start_time = Column(DateTime)
    end_time = Column(DateTime)
    status = Column(Enum("active", "inactive"), default="active")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    route = relationship("Route", back_populates="announcements")
    city = relationship("City")

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String(20), unique=True, nullable=False)
    nickname = Column(String(50))
    avatar = Column(String(200))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    favorites = relationship("Favorite", back_populates="user")
    reminders = relationship("Reminder", back_populates="user")
    feedbacks = relationship("Feedback", back_populates="user")
    crowd_reports = relationship("CrowdReport", back_populates="user")

class Favorite(Base):
    __tablename__ = "favorites"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    route_id = Column(Integer, ForeignKey("routes.id"))
    station_id = Column(Integer, ForeignKey("stations.id"))
    type = Column(Enum("route", "station"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="favorites")
    route = relationship("Route")
    station = relationship("Station")

class Reminder(Base):
    __tablename__ = "reminders"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    route_id = Column(Integer, ForeignKey("routes.id"))
    station_id = Column(Integer, ForeignKey("stations.id"))
    direction = Column(String(10))
    minutes_before = Column(Integer, default=5)
    enabled = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User", back_populates="reminders")
    route = relationship("Route")
    station = relationship("Station")

class CrowdReport(Base):
    __tablename__ = "crowd_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    route_id = Column(Integer, ForeignKey("routes.id"))
    station_id = Column(Integer, ForeignKey("stations.id"))
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"))
    crowd_level = Column(Enum("empty", "low", "medium", "high", "full"), nullable=False)
    reported_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="crowd_reports")
    route = relationship("Route")
    station = relationship("Station")
    vehicle = relationship("Vehicle")

class Feedback(Base):
    __tablename__ = "feedbacks"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    route_id = Column(Integer, ForeignKey("routes.id"))
    station_id = Column(Integer, ForeignKey("stations.id"))
    type = Column(Enum("delay", "overcrowding", "missed", "wrong_info", "other"), nullable=False)
    content = Column(Text)
    status = Column(Enum("pending", "processing", "resolved", "rejected"), default="pending")
    response = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime)
    
    user = relationship("User", back_populates="feedbacks")
    route = relationship("Route")
    station = relationship("Station")

class OnTimeRate(Base):
    __tablename__ = "on_time_rates"
    
    id = Column(Integer, primary_key=True, index=True)
    route_id = Column(Integer, ForeignKey("routes.id"))
    date = Column(Date, nullable=False)
    on_time_count = Column(Integer, default=0)
    total_count = Column(Integer, default=0)
    rate = Column(Float, default=0.0)
    
    route = relationship("Route")

class ApiLog(Base):
    __tablename__ = "api_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    endpoint = Column(String(100))
    method = Column(String(10))
    status_code = Column(Integer)
    response_time = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
