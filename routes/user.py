from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import db, User, Trek, Booking
from functools import wraps

def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in first.", "danger")
            return redirect(url_for("auth.index"))
        return f(*args, **kwargs)
    return wrapper

user_bp = Blueprint("user", __name__, url_prefix="/user")

@user_bp.route("/dashboard")
@login_required
def user_dashboard():
    open_treks = Trek.query.all()
    my_bookings = Booking.query.filter_by(user_id=session.get("user_id")).all()
    return render_template("user/user_dashboard.html", open_treks=open_treks, my_bookings=my_bookings)

@user_bp.route("/treks")
@login_required
def user_treks():
    treks = Trek.query.all()
    return render_template("user/browse_treks.html", treks=treks)

@user_bp.route("/trek/<int:tid>")
@login_required
def user_trek_detail(tid):
    trek = Trek.query.get_or_404(tid)
    return render_template("user/trek_detail.html", trek=trek)

@user_bp.route("/book/<int:tid>", methods=["POST"])
@login_required
def book_trek(tid):
    user_id = session.get("user_id")
    trek = Trek.query.get_or_404(tid)
    
    # 1. Check if the user has already booked this trek to prevent duplicates
    existing_booking = Booking.query.filter_by(user_id=user_id, trek_id=tid).first()
    if existing_booking:
        flash("You have already booked this trek!", "warning")
        return redirect(url_for("user.user_dashboard"))

    # 2. Proceed with booking if slots are available
    if trek.available_slots > 0:
        new_booking = Booking(
            user_id=user_id,
            trek_id=trek.id,
            status="Booked"
        )
        trek.available_slots -= 1
        db.system_add = db.session.add(new_booking)
        db.session.commit()
        flash("Trek booked successfully!", "success")
    else:
        flash("Sorry, no available slots left.", "danger")
        
    return redirect(url_for("user.user_dashboard"))

@user_bp.route("/bookings")
@login_required
def user_bookings():
    user_id = session.get("user_id")
    # Join Booking and Trek models so the template receives both elements per row
    all_bookings = (
        db.session.query(Booking, Trek)
        .join(Trek, Booking.trek_id == Trek.id)
        .filter(Booking.user_id == user_id)
        .all()
    )
    return render_template("user/my_bookings.html", all_bookings=all_bookings)

@user_bp.route("/history", endpoint="user_history")
@login_required
def user_history():
    user_id = session.get("user_id")
    # Fetch only bookings marked as completed for the current user joined with treks
    history_records = (
        db.session.query(Booking, Trek)
        .join(Trek, Booking.trek_id == Trek.id)
        .filter(Booking.user_id == user_id, Booking.status == "Completed")
        .all()
    )
    return render_template("user/history.html", history_records=history_records)

@user_bp.route("/booking/<int:bid>", endpoint="user_booking_detail")
@login_required
def user_booking_detail(bid):
    user_id = session.get("user_id")
    
    # Query the booking and join it with the respective Trek record securely
    booking_record = (
        db.session.query(Booking, Trek)
        .join(Trek, Booking.trek_id == Trek.id)
        .filter(Booking.id == bid, Booking.user_id == user_id)
        .first_or_404()
    )
    
    # Unpack the tuple
    booking, trek = booking_record
    
    return render_template("user/booking_detail.html", booking=booking, trek=trek)

@user_bp.route("/profile", methods=["GET", "POST"], endpoint="user_profile")
@login_required
def user_profile():
    user_id = session.get("user_id")
    user = User.query.get_or_404(user_id)
    
    if request.method == "POST":
        user.email = request.form.get("email")
        user.phone = request.form.get("phone")
        db.session.commit()
        flash("Profile updated successfully!", "success")
        return redirect(url_for("user.user_profile"))
        
    return render_template("user/user_profile.html", user=user)