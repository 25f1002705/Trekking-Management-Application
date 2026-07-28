from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = "users"
    
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), default="")
    password = db.Column(db.String(256), nullable=False)
    phone = db.Column(db.String(20), default="")
    role = db.Column(db.String(20), default="user") # 'admin', 'staff', 'user'
    status = db.Column(db.String(20), default="active") # 'active', 'Pending', 'Approved', 'Blacklisted'
    
    my_bookings = db.relationship("Booking", backref="user", lazy=True)
    assigned_treks = db.relationship("Trek", backref="staff", lazy=True)


class Trek(db.Model):
    __tablename__ = "treks"
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    location = db.Column(db.String(150), nullable=False)
    difficulty = db.Column(db.String(50), default="Moderate")
    duration_days = db.Column(db.Integer, default=1)
    total_slots = db.Column(db.Integer, default=10)
    available_slots = db.Column(db.Integer, default=10)
    start_date = db.Column(db.String(50), nullable=True)
    end_date = db.Column(db.String(50), nullable=True)
    status = db.Column(db.String(50), default="Open") # 'Open', 'Upcoming', 'Closed'
    description = db.Column(db.Text, nullable=True)
    
    assigned_staff_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    bookings = db.relationship("Booking", backref="trek", lazy=True)


class Booking(db.Model):
    __tablename__ = "bookings"
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    trek_id = db.Column(db.Integer, db.ForeignKey("treks.id"), nullable=False)
    booking_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default="Confirmed")