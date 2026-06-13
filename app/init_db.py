import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, Base
from app.models import City, Route, Station, RouteStation, Vehicle, Schedule, Announcement, User, Favorite, Reminder, CrowdReport, Feedback, OnTimeRate, ApiLog

Base.metadata.create_all(bind=engine)
print("Database tables created successfully")
