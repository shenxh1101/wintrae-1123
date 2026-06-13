from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime, timedelta, date
from geopy.distance import geodesic

from app.database import get_db
from app import crud, schemas, models

app = FastAPI(title="公交到站信息服务", version="1.0.0")

@app.get("/")
async def root():
    return {"message": "公交到站信息服务运行中"}

@app.get("/cities/", response_model=List[schemas.City])
def get_cities(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_cities(db, skip=skip, limit=limit)

@app.post("/cities/", response_model=schemas.City)
def create_city(city: schemas.CityCreate, db: Session = Depends(get_db)):
    db_city = crud.get_city_by_code(db, code=city.code)
    if db_city:
        raise HTTPException(status_code=400, detail="城市代码已存在")
    return crud.create_city(db=db, city=city)

@app.get("/routes/", response_model=schemas.RouteSearchResponse)
def search_routes(
    city_id: Optional[int] = None,
    keyword: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    routes, total = crud.search_routes(db, city_id=city_id, keyword=keyword, skip=skip, limit=limit)
    return {"routes": routes, "total": total}

@app.get("/routes/{route_id}", response_model=schemas.Route)
def get_route(route_id: int, db: Session = Depends(get_db)):
    route = crud.get_route(db, route_id=route_id)
    if not route:
        raise HTTPException(status_code=404, detail="线路不存在")
    return route

@app.get("/routes/{route_id}/stations", response_model=List[schemas.Station])
def get_route_stations(route_id: int, db: Session = Depends(get_db)):
    route = crud.get_route(db, route_id=route_id)
    if not route:
        raise HTTPException(status_code=404, detail="线路不存在")
    return crud.get_stations_by_route(db, route_id=route_id)

@app.post("/routes/", response_model=schemas.Route)
def create_route(route: schemas.RouteCreate, db: Session = Depends(get_db)):
    db_route = crud.get_route_by_code(db, code=route.code)
    if db_route:
        raise HTTPException(status_code=400, detail="线路代码已存在")
    return crud.create_route(db=db, route=route)

@app.get("/stations/", response_model=List[schemas.Station])
def search_stations(
    city_id: Optional[int] = None,
    keyword: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    stations, _ = crud.search_stations(db, city_id=city_id, keyword=keyword, skip=skip, limit=limit)
    return stations

@app.get("/stations/{station_id}", response_model=schemas.StationDetailResponse)
def get_station_detail(station_id: int, db: Session = Depends(get_db)):
    station = crud.get_station(db, station_id=station_id)
    if not station:
        raise HTTPException(status_code=404, detail="站点不存在")
    routes = crud.get_routes_by_station(db, station_id=station_id)
    return {"station": station, "routes": routes}

@app.post("/stations/", response_model=schemas.Station)
def create_station(station: schemas.StationCreate, db: Session = Depends(get_db)):
    db_station = crud.get_station_by_code(db, code=station.code)
    if db_station:
        raise HTTPException(status_code=400, detail="站点代码已存在")
    return crud.create_station(db=db, station=station)

@app.get("/vehicles/{route_id}", response_model=List[schemas.Vehicle])
def get_route_vehicles(route_id: int, db: Session = Depends(get_db)):
    route = crud.get_route(db, route_id=route_id)
    if not route:
        raise HTTPException(status_code=404, detail="线路不存在")
    return crud.get_vehicles_by_route(db, route_id=route_id)

@app.post("/vehicles/", response_model=schemas.Vehicle)
def create_vehicle(vehicle: schemas.VehicleCreate, db: Session = Depends(get_db)):
    return crud.create_vehicle(db=db, vehicle=vehicle)

@app.put("/vehicles/{vehicle_id}/position")
def update_vehicle_position(
    vehicle_id: int,
    latitude: float,
    longitude: float,
    current_station_id: Optional[int] = None,
    next_station_id: Optional[int] = None,
    speed: float = 0.0,
    db: Session = Depends(get_db)
):
    vehicle = crud.update_vehicle_position(db, vehicle_id, latitude, longitude, current_station_id, next_station_id, speed)
    if not vehicle:
        raise HTTPException(status_code=404, detail="车辆不存在")
    return vehicle

@app.get("/arrival/{route_id}/{station_id}", response_model=List[schemas.ArrivalPrediction])
def get_arrival_prediction(route_id: int, station_id: int, db: Session = Depends(get_db)):
    route = crud.get_route(db, route_id=route_id)
    station = crud.get_station(db, station_id=station_id)
    if not route or not station:
        raise HTTPException(status_code=404, detail="线路或站点不存在")
    
    vehicles = crud.get_vehicles_by_route(db, route_id=route_id)
    route_stations = crud.get_stations_by_route(db, route_id=route_id)
    station_index = next((i for i, s in enumerate(route_stations) if s.id == station_id), -1)
    
    predictions = []
    for vehicle in vehicles:
        if vehicle.current_station_id:
            current_idx = next((i for i, s in enumerate(route_stations) if s.id == vehicle.current_station_id), -1)
            if current_idx < station_index:
                stops_away = station_index - current_idx
                estimated_minutes = stops_away * 3
                distance = sum(
                    geodesic(
                        (route_stations[i].latitude, route_stations[i].longitude),
                        (route_stations[i+1].latitude, route_stations[i+1].longitude)
                    ).km for i in range(current_idx, min(station_index, len(route_stations)-1))
                )
                predictions.append(schemas.ArrivalPrediction(
                    vehicle_id=vehicle.id,
                    plate_number=vehicle.plate_number,
                    current_station_name=route_stations[current_idx].name if current_idx >= 0 else None,
                    next_station_name=route_stations[current_idx+1].name if current_idx+1 < len(route_stations) else None,
                    estimated_arrival_minutes=estimated_minutes,
                    estimated_arrival_time=datetime.utcnow() + timedelta(minutes=estimated_minutes),
                    distance=distance
                ))
    
    return sorted(predictions, key=lambda x: x.estimated_arrival_minutes)

@app.get("/transfer")
def get_transfer_suggestion(
    start_station: str,
    end_station: str,
    city_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    start_stations, _ = crud.search_stations(db, city_id=city_id, keyword=start_station)
    end_stations, _ = crud.search_stations(db, city_id=city_id, keyword=end_station)
    
    if not start_stations or not end_stations:
        raise HTTPException(status_code=404, detail="起点或终点站点不存在")
    
    start_station_obj = start_stations[0]
    end_station_obj = end_stations[0]
    
    start_routes = crud.get_routes_by_station(db, start_station_obj.id)
    end_routes = crud.get_routes_by_station(db, end_station_obj.id)
    
    direct_routes = [r for r in start_routes if r in end_routes]
    
    if direct_routes:
        return schemas.TransferResult(
            options=[schemas.TransferOption(
                route_name=direct_routes[0].name,
                board_station=start_station_obj.name,
                alight_station=end_station_obj.name,
                stops=direct_routes[0].total_stations or 10,
                walking_distance=0.0
            )],
            total_transfers=0,
            estimated_time=(direct_routes[0].total_stations or 10) * 3
        )
    
    transfer_options = []
    for start_route in start_routes:
        for end_route in end_routes:
            if start_route.id != end_route.id:
                start_stops = crud.get_stations_by_route(db, start_route.id)
                end_stops = crud.get_stations_by_route(db, end_route.id)
                common_stations = [s for s in start_stops if s in end_stops]
                if common_stations:
                    transfer_options.append(schemas.TransferOption(
                        route_name=f"{start_route.name} -> {end_route.name}",
                        board_station=start_station_obj.name,
                        alight_station=end_station_obj.name,
                        stops=len(start_stops) + len(end_stops),
                        walking_distance=0.5
                    ))
    
    return schemas.TransferResult(
        options=transfer_options[:3],
        total_transfers=1,
        estimated_time=45
    )

@app.get("/nearby-stations")
def get_nearby_stations(
    latitude: float,
    longitude: float,
    radius: float = 1.0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    all_stations = db.query(models.Station).all()
    nearby = []
    for station in all_stations:
        distance = geodesic((latitude, longitude), (station.latitude, station.longitude)).km
        if distance <= radius:
            routes = crud.get_routes_by_station(db, station.id)
            nearby.append(schemas.NearbyStation(
                station_id=station.id,
                station_name=station.name,
                latitude=station.latitude,
                longitude=station.longitude,
                distance=distance,
                routes=[r.name for r in routes]
            ))
    return sorted(nearby, key=lambda x: x.distance)[:limit]

@app.get("/users/{user_id}/favorites", response_model=List[schemas.Favorite])
def get_user_favorites(user_id: int, db: Session = Depends(get_db)):
    return crud.get_favorites_by_user(db, user_id=user_id)

@app.post("/users/{user_id}/favorites", response_model=schemas.Favorite)
def add_favorite(user_id: int, favorite: schemas.FavoriteCreate, db: Session = Depends(get_db)):
    return crud.create_favorite(db, user_id=user_id, favorite=favorite)

@app.delete("/users/{user_id}/favorites/{favorite_id}")
def remove_favorite(user_id: int, favorite_id: int, db: Session = Depends(get_db)):
    success = crud.delete_favorite(db, user_id=user_id, favorite_id=favorite_id)
    if not success:
        raise HTTPException(status_code=404, detail="收藏不存在")
    return {"message": "删除成功"}

@app.get("/users/{user_id}/reminders", response_model=List[schemas.Reminder])
def get_user_reminders(user_id: int, db: Session = Depends(get_db)):
    return crud.get_reminders_by_user(db, user_id=user_id)

@app.post("/users/{user_id}/reminders", response_model=schemas.Reminder)
def create_reminder(user_id: int, reminder: schemas.ReminderCreate, db: Session = Depends(get_db)):
    return crud.create_reminder(db, user_id=user_id, reminder=reminder)

@app.put("/users/{user_id}/reminders/{reminder_id}")
def update_reminder(
    user_id: int,
    reminder_id: int,
    enabled: Optional[bool] = None,
    minutes_before: Optional[int] = None,
    db: Session = Depends(get_db)
):
    reminder = crud.update_reminder(db, user_id=user_id, reminder_id=reminder_id, enabled=enabled, minutes_before=minutes_before)
    if not reminder:
        raise HTTPException(status_code=404, detail="提醒不存在")
    return reminder

@app.delete("/users/{user_id}/reminders/{reminder_id}")
def remove_reminder(user_id: int, reminder_id: int, db: Session = Depends(get_db)):
    success = crud.delete_reminder(db, user_id=user_id, reminder_id=reminder_id)
    if not success:
        raise HTTPException(status_code=404, detail="提醒不存在")
    return {"message": "删除成功"}

@app.post("/crowd-report", response_model=schemas.CrowdReport)
def report_crowd(crowd_report: schemas.CrowdReportCreate, user_id: int, db: Session = Depends(get_db)):
    return crud.create_crowd_report(db, user_id=user_id, report=crowd_report)

@app.get("/crowd-level/{route_id}")
def get_crowd_level(route_id: int, db: Session = Depends(get_db)):
    level = crud.get_crowd_level_by_route(db, route_id=route_id)
    return {"route_id": route_id, "crowd_level": level}

@app.get("/announcements")
def get_announcements(
    city_id: Optional[int] = None,
    route_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    return crud.get_announcements(db, city_id=city_id, route_id=route_id)

@app.get("/schedules/{route_id}", response_model=List[schemas.Schedule])
def get_route_schedules(route_id: int, db: Session = Depends(get_db)):
    route = crud.get_route(db, route_id=route_id)
    if not route:
        raise HTTPException(status_code=404, detail="线路不存在")
    return crud.get_schedules_by_route(db, route_id=route_id)

@app.get("/on-time-rate/{route_id}")
def get_on_time_rate(
    route_id: int,
    days: int = 7,
    db: Session = Depends(get_db)
):
    end_date = date.today()
    start_date = end_date - timedelta(days=days)
    rates = crud.get_on_time_rate(db, route_id=route_id, start_date=start_date, end_date=end_date)
    avg_rate = sum(r.rate for r in rates) / len(rates) if rates else 0.0
    return {"route_id": route_id, "average_rate": avg_rate, "history": rates}

@app.post("/feedback", response_model=schemas.Feedback)
def submit_feedback(feedback: schemas.FeedbackCreate, user_id: int, db: Session = Depends(get_db)):
    return crud.create_feedback(db, user_id=user_id, feedback=feedback)

@app.get("/admin/feedbacks", response_model=List[schemas.Feedback])
def get_feedbacks(status: Optional[str] = None, db: Session = Depends(get_db)):
    return crud.get_feedbacks(db, status=status)

@app.put("/admin/feedbacks/{feedback_id}")
def process_feedback(
    feedback_id: int,
    status: str,
    response: Optional[str] = None,
    db: Session = Depends(get_db)
):
    feedback = crud.process_feedback(db, feedback_id=feedback_id, status=status, response=response)
    if not feedback:
        raise HTTPException(status_code=404, detail="反馈不存在")
    return feedback

@app.post("/admin/announcements", response_model=schemas.Announcement)
def create_announcement(announcement: schemas.AnnouncementCreate, db: Session = Depends(get_db)):
    return crud.create_announcement(db, announcement=announcement)

@app.get("/admin/api-stats", response_model=schemas.ApiStats)
def get_api_stats(hours: int = 24, db: Session = Depends(get_db)):
    return crud.get_api_stats(db, hours=hours)

@app.post("/users/", response_model=schemas.User)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_phone(db, phone=user.phone)
    if db_user:
        raise HTTPException(status_code=400, detail="用户已存在")
    return crud.create_user(db=db, user=user)

@app.get("/users/{user_id}", response_model=schemas.User)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = crud.get_user(db, user_id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return user

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
