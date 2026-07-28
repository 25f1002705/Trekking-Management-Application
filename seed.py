"""
Simple Database Seeding Script for Trekking Management Application
Run this in your terminal: python seed.py
"""
from werkzeug.security import generate_password_hash
from app import app
from models import db, User, Trek, Booking

with app.app_context():
    # 1. Clear existing database records to avoid duplicates
    print("Clearing old records...")
    Booking.query.delete()
    Trek.query.delete()
    User.query.filter(User.role != "admin").delete()
    db.session.commit()

    # 2. Create sample Staff members (6 total: 1 original + 5 new)
    print("Creating sample staff members...")
    staff_list = []
    
    staff1 = User(
        username="staff_john",
        email="staff@trekking.com",
        password=generate_password_hash("password123"),
        full_name="John Guide",
        phone="+919876543210",
        role="staff",
        status="active"
    )
    staff_list.append(staff1)

    additional_staff_data = [
        ("staff_sarah", "sarah@trekking.com", "Sarah Jenkins", "+919876543211", "active"),
        ("staff_mike", "mike@trekking.com", "Mike Ross", "+919876543212", "active"),
        ("staff_priya", "priya@trekking.com", "Priya Das", "+919876543213", "pending"),
        ("staff_david", "david@trekking.com", "David Miller", "+919876543214", "active"),
        ("staff_ananya", "ananya@trekking.com", "Ananya Roy", "+919876543215", "blacklisted")
    ]

    for uname, mail, fname, ph, st in additional_staff_data:
        s_member = User(
            username=uname,
            email=mail,
            password=generate_password_hash("password123"),
            full_name=fname,
            phone=ph,
            role="staff",
            status=st
        )
        staff_list.append(s_member)

    db.session.add_all(staff_list)
    db.session.commit()

    # 3. Create sample Users / Trekkers (9 total: 1 original + 8 new)
    print("Creating sample user accounts...")
    user_list = []

    user1 = User(
        username="trekker_amit",
        email="user@trekking.com",
        password=generate_password_hash("password123"),
        full_name="Amit Sharma",
        phone="+919123456789",
        role="user",
        status="active"
    )
    user_list.append(user1)

    additional_user_data = [
        ("trekker_neha", "neha@trekking.com", "Neha Gupta", "+919123456790"),
        ("trekker_rahul", "rahul@trekking.com", "Rahul Verma", "+919123456791"),
        ("trekker_pooja", "pooja@trekking.com", "Pooja Sen", "+919123456792"),
        ("trekker_vikram", "vikram@trekking.com", "Vikram Singh", "+919123456793"),
        ("trekker_tanvi", "tanvi@trekking.com", "Tanvi Bose", "+919123456794"),
        ("trekker_karan", "karan@trekking.com", "Karan Mehta", "+919123456795"),
        ("trekker_sneha", "sneha@trekking.com", "Sneha Mukherjee", "+919123456796"),
        ("trekker_rohan", "rohan@trekking.com", "Rohan Chatterjee", "+919123456797")
    ]

    for uname, mail, fname, ph in additional_user_data:
        u_member = User(
            username=uname,
            email=mail,
            password=generate_password_hash("password123"),
            full_name=fname,
            phone=ph,
            role="user",
            status="active"
        )
        user_list.append(u_member)

    db.session.add_all(user_list)
    db.session.commit()

    # 4. Create sample Treks assigned to active staff members
    print("Creating sample treks...")
    trek1 = Trek(
        name="Everest Base Camp Trek",
        location="Nepal",
        difficulty="Moderate",
        duration_days=10,
        total_slots=20,
        available_slots=19,
        assigned_staff_id=staff1.id,
        status="Open",
        start_date="2026-05-10",
        end_date="2026-05-20",
        description="An amazing guided expedition through scenic mountain trails."
    )
    
    trek2 = Trek(
        name="Valley of Flowers Trek",
        location="India",
        difficulty="Easy",
        duration_days=6,
        total_slots=15,
        available_slots=15,
        assigned_staff_id=staff_list[1].id,
        status="Open",
        start_date="2026-06-01",
        end_date="2026-06-07",
        description="Explore vibrant alpine meadows and stunning Himalayan flora."
    )

    db.session.add_all([trek1, trek2])
    db.session.commit()

    # 5. Create sample Bookings
    print("Creating sample bookings...")
    booking1 = Booking(
        user_id=user1.id,
        trek_id=trek1.id,
        status="Booked"
    )
    
    booking2 = Booking(
        user_id=user_list[1].id,
        trek_id=trek1.id,
        status="Booked"
    )

    db.session.add_all([booking1, booking2])
    db.session.commit()

    print("Database seeded successfully with expanded staff and users!")
    print("Login Credentials (All passwords are 'password123'):")
    print(" - Admin: admin / admin123")
    print(" - Staff: staff_john / password123 (and staff_sarah, staff_mike, etc.)")
    print(" - User:  trekker_amit / password123 (and trekker_neha, trekker_rahul, etc.)")