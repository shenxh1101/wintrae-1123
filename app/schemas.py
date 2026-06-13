from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List, Union

class CityBase(BaseModel):
    name: str
    code: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class CityCreate(CityBase):
    pass

class City(CityBase):
    id: int
    created_at: datetime
    
    class Config:
        orm_mode = True

class StationBase(BaseModel):
    name: str
    code: str
    latitude: float
    longitude: float
    address: Optional[str] = None

class StationCreate(StationBase):
    city_id: int

class Station(StationBase):
    id: int
    city_id: int
    created_at: datetime
    
    class Config:
        orm_mode = True

class RouteBase(BaseModel):
    name: str
    code: str
    direction: str
    start_station: Optional[str] = None
    end_station: Optional[str] = None
    total_stations: Optional[int] = None
    distance: Optional[float] = None

class RouteCreate(RouteBase):
    city_id: int

class Route(RouteBase):
    id: int
    city_id: int
    status: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        orm_mode = True

class RouteWithStations(Route):
    stations: List[Station] = []

class RouteStationCreate(BaseModel):
    route_id: int
    station_id: int
    order: int
    distance_from_start: Optional[float] = None

class RouteStation(RouteStationCreate):
    id: int
    
    class Config:
        orm_mode = True

class VehicleBase(BaseModel):
    plate_number: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    current_station_id: Optional[int] = None
    next_station_id: Optional[int] = None
    speed: Optional[float] = None
    status: Optional[str] = "running"

class VehicleCreate(VehicleBase):
    route_id: int

class Vehicle(VehicleBase):
    id: int
    route_id: int
    updated_at: datetime
    
    class Config:
        orm_mode = True

class ScheduleBase(BaseModel):
    day_type: str = "weekday"
    first_departure: str
    last_departure: str
    interval: Optional[int] = None

class ScheduleCreate(ScheduleBase):
    route_id: int

class Schedule(ScheduleBase):
    id: int
    route_id: int
    created_at: datetime
    
    class Config:
        orm_mode = True

class AnnouncementBase(BaseModel):
    title: str
    content: str
    type: str = "other"
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None

class AnnouncementCreate(AnnouncementBase):
    route_id: Optional[int] = None
    city_id: Optional[int] = None

class Announcement(AnnouncementBase):
    id: int
    route_id: Optional[int] = None
    city_id: Optional[int] = None
    status: str
    created_at: datetime
    
    class Config:
        orm_mode = True

class UserBase(BaseModel):
    phone: str
    nickname: Optional[str] = None
    avatar: Optional[str] = None

class UserCreate(UserBase):
    pass

class User(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        orm_mode = True

class FavoriteCreate(BaseModel):
    type: str
    route_id: Optional[int] = None
    station_id: Optional[int] = None

class Favorite(FavoriteCreate):
    id: int
    user_id: int
    created_at: datetime
    
    class Config:
        orm_mode = True

class ReminderCreate(BaseModel):
    route_id: int
    station_id: int
    direction: str
    minutes_before: int = 5
    enabled: bool = True

class Reminder(ReminderCreate):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        orm_mode = True

class CrowdReportCreate(BaseModel):
    route_id: int
    station_id: Optional[int] = None
    vehicle_id: Optional[int] = None
    crowd_level: str

class CrowdReport(CrowdReportCreate):
    id: int
    user_id: int
    reported_at: datetime
    
    class Config:
        orm_mode = True

class FeedbackCreate(BaseModel):
    route_id: Optional[int] = None
    station_id: Optional[int] = None
    type: str
    content: Optional[str] = None

class Feedback(FeedbackCreate):
    id: int
    user_id: int
    status: str
    response: Optional[str] = None
    created_at: datetime
    processed_at: Optional[datetime] = None
    
    class Config:
        orm_mode = True

class OnTimeRateBase(BaseModel):
    date: datetime
    on_time_count: int = 0
    total_count: int = 0
    rate: float = 0.0

class OnTimeRate(OnTimeRateBase):
    id: int
    route_id: int
    
    class Config:
        orm_mode = True

class ApiLogBase(BaseModel):
    endpoint: str
    method: str
    status_code: int
    response_time: float

class ApiLog(ApiLogBase):
    id: int
    created_at: datetime
    
    class Config:
        orm_mode = True

class ArrivalPrediction(BaseModel):
    vehicle_id: int
    plate_number: str
    current_station_name: Optional[str] = None
    next_station_name: Optional[str] = None
    estimated_arrival_minutes: int
    estimated_arrival_time: datetime
    distance: float

class RouteSearchResponse(BaseModel):
    routes: List[Route]
    total: int

class StationDetailResponse(BaseModel):
    station: Station
    routes: List[Route]

class TransferOption(BaseModel):
    route_name: str
    board_station: str
    alight_station: str
    stops: int
    walking_distance: float

class TransferResult(BaseModel):
    options: List[TransferOption]
    total_transfers: int
    estimated_time: int

class NearbyStation(BaseModel):
    station_id: int
    station_name: str
    latitude: float
    longitude: float
    distance: float
    routes: List[str]

class ApiStats(BaseModel):
    total_calls: int
    success_rate: float
    avg_response_time: float
    top_endpoints: List[str]
