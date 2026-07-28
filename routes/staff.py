from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import db, User, Trek, Booking
from functools import wraps

def staff_guard(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if session.get("role") != "staff":
            flash("Staff privileges required.", "danger")
            return redirect(url_for("auth.index"))
        return f(*args, **kwargs)
    return wrapper

staff_bp = Blueprint("staff", __name__, url_prefix="/staff")

@staff_bp.route("/dashboard", endpoint="staff_dashboard")
@staff_guard
def staff_dashboard():
    staff_id = session.get("user_id")
    
    # Fetch all treks assigned to this staff member using the correct column name
    assigned_treks = Trek.query.filter_by(assigned_staff_id=staff_id).all()
    
    # Calculate top summary card metrics
    assigned_treks_count = len(assigned_treks)
    open_treks_count = sum(1 for t in assigned_treks if t.status == "Open")
    
    total_participants_count = 0
    
    # Enrich each trek object with its live participant count so trek.participants_count works in the loop
    for trek in assigned_treks:
        p_count = Booking.query.filter_by(trek_id=trek.id).count()
        trek.participants_count = p_count
        total_participants_count += p_count

    return render_template(
        "staff/staff_dashboard.html",
        assigned_treks=assigned_treks,
        assigned_treks_count=assigned_treks_count,
        open_treks_count=open_treks_count,
        total_participants_count=total_participants_count
    )

@staff_bp.route("/my-treks", endpoint="manage_trek_list")
@staff_guard
def my_treks():
    # Show all treks assigned to this staff member
    staff_id = session.get("user_id")
    treks = Trek.query.filter_by(assigned_staff_id=staff_id).all()
    return render_template("staff/my_treks.html", treks=treks)

@staff_bp.route("/manage/<int:tid>", endpoint="manage_trek")
@staff_guard
def manage_trek(tid):
    trek = Trek.query.get_or_404(tid)
    
    # Query all participant bookings associated with this trek joined with User model
    participants = (
        db.session.query(Booking, User)
        .join(User, Booking.user_id == User.id)
        .filter(Booking.trek_id == tid)
        .all()
    )
    
    return render_template("staff/manage_assigned_trek.html", trek=trek, participants=participants)

@staff_bp.route("/status/<int:tid>/<string:new_status>", methods=["POST"], endpoint="update_trek_status")
@staff_guard
def update_trek_status(tid, new_status):
    trek = Trek.query.get_or_404(tid)
    trek.status = new_status
    
    # Fetch all participant bookings for this trek
    bookings = Booking.query.filter_by(trek_id=tid).all()
    
    # If trek is marked as Completed, update all participant bookings to Completed
    if new_status == "Completed":
        for b in bookings:
            b.status = "Completed"
    else:
        # If the trek is changed back to Ongoing, Open, or any active status, 
        # revert active bookings back to 'Booked' (or your default active status)
        for b in bookings:
            if b.status == "Completed":
                b.status = "Booked"
            
    db.session.commit()
    flash(f"Trek status updated successfully to '{new_status}'!", "success")
    return redirect(url_for("staff.manage_trek", tid=tid))

@staff_bp.route("/participants", endpoint="staff_participants")
@staff_guard
def staff_participants():
    staff_id = session.get("user_id")
    
    # Fetch all treks assigned to this staff member
    assigned_treks = Trek.query.filter_by(assigned_staff_id=staff_id).all()
    
    # Build a paired structure of treks and their corresponding participant bookings & users
    trek_participants_list = []
    for trek in assigned_treks:
        participants = (
            db.session.query(Booking, User)
            .join(User, Booking.user_id == User.id)
            .filter(Booking.trek_id == trek.id)
            .all()
        )
        trek_participants_list.append((trek, participants))
        
    return render_template("staff/staff_participants.html", trek_participants_list=trek_participants_list)

@staff_bp.route("/profile", methods=["GET", "POST"], endpoint="staff_profile")
@staff_guard
def staff_profile():
    staff_id = session.get("user_id")
    staff_user = User.query.get_or_404(staff_id)
    
    if request.method == "POST":
        staff_user.email = request.form.get("email")
        staff_user.phone = request.form.get("phone")
        db.session.commit()
        flash("Profile updated successfully!", "success")
        return redirect(url_for("staff.staff_profile"))
        
    return render_template("staff/staff_profile.html", staff_user=staff_user)