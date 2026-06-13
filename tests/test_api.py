from fastapi.testclient import TestClient
from app.main import app
from app.database import get_db, Base, engine
from app import crud, schemas

client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "公交到站信息服务运行中"}

def test_create_city():
    response = client.post(
        "/cities/",
        json={"name": "测试城市", "code": "TEST", "latitude": 39.9042, "longitude": 116.4074}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "测试城市"
    assert data["code"] == "TEST"

def test_create_route():
    response = client.post(
        "/routes/",
        json={"name": "1路", "code": "R001", "direction": "上行", "city_id": 1, "start_station": "起点站", "end_station": "终点站"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "1路"
    assert data["code"] == "R001"

def test_search_routes():
    response = client.get("/routes/?keyword=1路")
    assert response.status_code == 200
    data = response.json()
    assert "routes" in data
    assert "total" in data

def test_create_station():
    response = client.post(
        "/stations/",
        json={"name": "测试站", "code": "S001", "latitude": 39.9042, "longitude": 116.4074, "city_id": 1}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "测试站"
    assert data["code"] == "S001"

def test_search_stations():
    response = client.get("/stations/?keyword=测试")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_create_user():
    response = client.post(
        "/users/",
        json={"phone": "13800138000", "nickname": "测试用户"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["phone"] == "13800138000"
    assert data["nickname"] == "测试用户"

def test_add_favorite():
    response = client.post(
        "/users/1/favorites",
        json={"type": "route", "route_id": 1}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["type"] == "route"
    assert data["route_id"] == 1

def test_create_reminder():
    response = client.post(
        "/users/1/reminders",
        json={"route_id": 1, "station_id": 1, "direction": "上行", "minutes_before": 5}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["route_id"] == 1
    assert data["station_id"] == 1

def test_get_nearby_stations():
    response = client.get("/nearby-stations/?latitude=39.9042&longitude=116.4074&radius=1.0")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_get_announcements():
    response = client.get("/announcements/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_create_feedback():
    response = client.post(
        "/feedback?user_id=1",
        json={"type": "delay", "content": "车辆晚点"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["type"] == "delay"
    assert data["content"] == "车辆晚点"

if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
