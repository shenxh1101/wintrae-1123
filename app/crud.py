from sqlalchemy.orm import Session
from app import models, schemas
from datetime import datetime, date, timedelta
from typing import Optional, List

def get_city(db: Session, city_id: int):
    return db.query(models.City).filter(models.City.id == city_id).first()

def get_city_by_code(db: Session, code: str):
    return db.query(models.City).filter(models.City.code == code).first()

def get_cities(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.City).offset(skip).limit(limit).all()

def create_city(db: Session, city: schemas.CityCreate):
    db_city = models.City(**city.dict())
    db.add(db_city)
    db.commit()
    db.refresh(db_city)
    return db_city

def get_route(db: Session, route_id: int):
    return db.query(models.Route).filter(models.Route.id == route_id).first()

def get_route_by_code(db: Session, code: str):
    return db.query(models.Route).filter(models.Route.code == code).first()

def search_routes(db: Session, city_id: Optional[int] = None, keyword: Optional[str] = None, skip: int = 0, limit: int = 20):
    query = db.query(models.Route)
    if city_id:
        query = query.filter(models.Route.city_id == city_id)
    if keyword:
        query = query.filter(models.Route.name.contains(keyword) | models.Route.code.contains(keyword))
    query = query.filter(models.Route.status == "active")
    return query.offset(skip).limit(limit).all(), query.count()

def get_routes_by_city(db: Session, city_id: int):
    return db.query(models.Route).filter(models.Route.city_id == city_id, models.Route.status == "active").all()

def create_route(db: Session, route: schemas.RouteCreate):
    db_route = models.Route(**route.dict())
    db.add(db_route)
    db.commit()
    db.refresh(db_route)
    return db_route

def get_station(db: Session, station_id: int):
    return db.query(models.Station).filter(models.Station.id == station_id).first()

def get_station_by_code(db: Session, code: str):
    return db.query(models.Station).filter(models.Station.code == code).first()

def search_stations(db: Session, city_id: Optional[int] = None, keyword: Optional[str] = None, skip: int = 0, limit: int = 20):
    query = db.query(models.Station)
    if city_id:
        query = query.filter(models.Station.city_id == city_id)
    if keyword:
        query = query.filter(models.Station.name.contains(keyword))
    return query.offset(skip).limit(limit).all(), query.count()

def get_stations_by_route(db: Session, route_id: int):
    route_stations = db.query(models.RouteStation).filter(models.RouteStation.route_id == route_id).order_by(models.RouteStation.order).all()
    station_ids = [rs.station_id for rs in route_stations]
    stations = db.query(models.Station).filter(models.Station.id.in_(station_ids)).all()
    station_map = {s.id: s for s in stations}
    return [station_map[rs.station_id] for rs in route_stations]

def get_routes_by_station(db: Session, station_id: int):
    route_stations = db.query(models.RouteStation).filter(models.RouteStation.station_id == station_id).all()
    route_ids = [rs.route_id for rs in route_stations]
    return db.query(models.Route).filter(models.Route.id.in_(route_ids), models.Route.status == "active").all()

def create_station(db: Session, station: schemas.StationCreate):
    db_station = models.Station(**station.dict())
    db.add(db_station)
    db.commit()
    db.refresh(db_station)
    return db_station

def create_route_station(db: Session, route_station: schemas.RouteStationCreate):
    db_rs = models.RouteStation(**route_station.dict())
    db.add(db_rs)
    db.commit()
    db.refresh(db_rs)
    return db_rs

def get_vehicles_by_route(db: Session, route_id: int):
    return db.query(models.Vehicle).filter(models.Vehicle.route_id == route_id, models.Vehicle.status != "offline").all()

def get_vehicle(db: Session, vehicle_id: int):
    return db.query(models.Vehicle).filter(models.Vehicle.id == vehicle_id).first()

def create_vehicle(db: Session, vehicle: schemas.VehicleCreate):
    db_vehicle = models.Vehicle(**vehicle.dict())
    db.add(db_vehicle)
    db.commit()
    db.refresh(db_vehicle)
    return db_vehicle

def update_vehicle_position(db: Session, vehicle_id: int, latitude: float, longitude: float, current_station_id: Optional[int], next_station_id: Optional[int], speed: float):
    db_vehicle = get_vehicle(db, vehicle_id)
    if db_vehicle:
        db_vehicle.latitude = latitude
        db_vehicle.longitude = longitude
        db_vehicle.current_station_id = current_station_id
        db_vehicle.next_station_id = next_station_id
        db_vehicle.speed = speed
        db_vehicle.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_vehicle)
    return db_vehicle

def get_schedules_by_route(db: Session, route_id: int):
    return db.query(models.Schedule).filter(models.Schedule.route_id == route_id).all()

def create_schedule(db: Session, schedule: schemas.ScheduleCreate):
    db_schedule = models.Schedule(**schedule.dict())
    db.add(db_schedule)
    db.commit()
    db.refresh(db_schedule)
    return db_schedule

def get_announcements(db: Session, city_id: Optional[int] = None, route_id: Optional[int] = None):
    query = db.query(models.Announcement).filter(models.Announcement.status == "active")
    now = datetime.utcnow()
    query = query.filter(
        (models.Announcement.start_time.is_(None) | (models.Announcement.start_time <= now)) &
        (models.Announcement.end_time.is_(None) | (models.Announcement.end_time >= now))
    )
    if city_id:
        query = query.filter(models.Announcement.city_id == city_id)
    if route_id:
        query = query.filter(models.Announcement.route_id == route_id)
    return query.all()

def create_announcement(db: Session, announcement: schemas.AnnouncementCreate):
    db_announcement = models.Announcement(**announcement.dict())
    db.add(db_announcement)
    db.commit()
    db.refresh(db_announcement)
    return db_announcement

def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_phone(db: Session, phone: str):
    return db.query(models.User).filter(models.User.phone == phone).first()

def create_user(db: Session, user: schemas.UserCreate):
    db_user = models.User(**user.dict())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_favorites_by_user(db: Session, user_id: int):
    return db.query(models.Favorite).filter(models.Favorite.user_id == user_id).all()

def create_favorite(db: Session, user_id: int, favorite: schemas.FavoriteCreate):
    existing = db.query(models.Favorite).filter(
        models.Favorite.user_id == user_id,
        models.Favorite.type == favorite.type,
        models.Favorite.route_id == favorite.route_id,
        models.Favorite.station_id == favorite.station_id
    ).first()
    if existing:
        return existing
    db_favorite = models.Favorite(user_id=user_id, **favorite.dict())
    db.add(db_favorite)
    db.commit()
    db.refresh(db_favorite)
    return db_favorite

def delete_favorite(db: Session, user_id: int, favorite_id: int):
    db_favorite = db.query(models.Favorite).filter(models.Favorite.id == favorite_id, models.Favorite.user_id == user_id).first()
    if db_favorite:
        db.delete(db_favorite)
        db.commit()
        return True
    return False

def get_reminders_by_user(db: Session, user_id: int):
    return db.query(models.Reminder).filter(models.Reminder.user_id == user_id).all()

def create_reminder(db: Session, user_id: int, reminder: schemas.ReminderCreate):
    db_reminder = models.Reminder(user_id=user_id, **reminder.dict())
    db.add(db_reminder)
    db.commit()
    db.refresh(db_reminder)
    return db_reminder

def update_reminder(db: Session, user_id: int, reminder_id: int, enabled: Optional[bool] = None, minutes_before: Optional[int] = None):
    db_reminder = db.query(models.Reminder).filter(models.Reminder.id == reminder_id, models.Reminder.user_id == user_id).first()
    if db_reminder:
        if enabled is not None:
            db_reminder.enabled = enabled
        if minutes_before is not None:
            db_reminder.minutes_before = minutes_before
        db_reminder.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_reminder)
    return db_reminder

def delete_reminder(db: Session, user_id: int, reminder_id: int):
    db_reminder = db.query(models.Reminder).filter(models.Reminder.id == reminder_id, models.Reminder.user_id == user_id).first()
    if db_reminder:
        db.delete(db_reminder)
        db.commit()
        return True
    return False

def create_crowd_report(db: Session, user_id: int, report: schemas.CrowdReportCreate):
    db_report = models.CrowdReport(user_id=user_id, **report.dict())
    db.add(db_report)
    db.commit()
    db.refresh(db_report)
    return db_report

def get_crowd_level_by_route(db: Session, route_id: int):
    reports = db.query(models.CrowdReport).filter(
        models.CrowdReport.route_id == route_id,
        models.CrowdReport.reported_at >= datetime.utcnow() - timedelta(hours=1)
    ).all()
    if not reports:
        return "medium"
    level_counts = {"empty": 0, "low": 0, "medium": 0, "high": 0, "full": 0}
    for r in reports:
        level_counts[r.crowd_level] += 1
    return max(level_counts, key=level_counts.get)

def create_feedback(db: Session, user_id: int, feedback: schemas.FeedbackCreate):
    db_feedback = models.Feedback(user_id=user_id, **feedback.dict())
    db.add(db_feedback)
    db.commit()
    db.refresh(db_feedback)
    return db_feedback

def get_feedbacks(db: Session, status: Optional[str] = None):
    query = db.query(models.Feedback)
    if status:
        query = query.filter(models.Feedback.status == status)
    return query.all()

def process_feedback(db: Session, feedback_id: int, status: str, response: Optional[str] = None):
    db_feedback = db.query(models.Feedback).filter(models.Feedback.id == feedback_id).first()
    if db_feedback:
        db_feedback.status = status
        db_feedback.response = response
        db_feedback.processed_at = datetime.utcnow()
        db.commit()
        db.refresh(db_feedback)
    return db_feedback

def get_on_time_rate(db: Session, route_id: int, start_date: Optional[date] = None, end_date: Optional[date] = None):
    query = db.query(models.OnTimeRate).filter(models.OnTimeRate.route_id == route_id)
    if start_date:
        query = query.filter(models.OnTimeRate.date >= start_date)
    if end_date:
        query = query.filter(models.OnTimeRate.date <= end_date)
    return query.all()

def create_on_time_rate(db: Session, route_id: int, date: date, on_time_count: int, total_count: int):
    rate = on_time_count / total_count if total_count > 0 else 0.0
    db_rate = models.OnTimeRate(route_id=route_id, date=date, on_time_count=on_time_count, total_count=total_count, rate=rate)
    db.add(db_rate)
    db.commit()
    db.refresh(db_rate)
    return db_rate

def create_api_log(db: Session, endpoint: str, method: str, status_code: int, response_time: float):
    db_log = models.ApiLog(endpoint=endpoint, method=method, status_code=status_code, response_time=response_time)
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log

def get_api_stats(db: Session, hours: int = 24):
    since = datetime.utcnow() - timedelta(hours=hours)
    logs = db.query(models.ApiLog).filter(models.ApiLog.created_at >= since).all()
    if not logs:
        return {"total_calls": 0, "success_rate": 0.0, "avg_response_time": 0.0, "top_endpoints": []}
    
    total_calls = len(logs)
    success_count = sum(1 for l in logs if 200 <= l.status_code < 400)
    success_rate = success_count / total_calls if total_calls > 0 else 0.0
    avg_response_time = sum(l.response_time for l in logs) / total_calls if total_calls > 0 else 0.0
    
    endpoint_counts = {}
    for l in logs:
        endpoint_counts[l.endpoint] = endpoint_counts.get(l.endpoint, 0) + 1
    top_endpoints = [ep for ep, _ in sorted(endpoint_counts.items(), key=lambda x: x[1], reverse=True)[:5]]
    
    return {
        "total_calls": total_calls,
        "success_rate": success_rate,
        "avg_response_time": avg_response_time,
        "top_endpoints": top_endpoints
    }
