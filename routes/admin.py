from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import db, User, Trek, Booking
from functools import wraps

def admin_guard(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if session.get("role") != "admin":
            flash("Admin privilege required.", "danger")
            return redirect(url_for("auth.index"))
        return f(*args, **kwargs)
    return wrapper

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

@admin_bp.route("/dashboard", endpoint="route_admin_dashboard")
@admin_guard
def admin_dashboard():
    stats = {
        "treks": Trek.query.count(),
        "bookings": Booking.query.count()
    }
    return render_template("admin/admin_dash.html", stats=stats)

@admin_bp.route("/treks", endpoint="handle_trek_management")
@admin_guard
def admin_treks():
    # Capture search filter if submitted from the search input field
    search_query = request.args.get("search_query", "").strip()
    
    if search_query:
        treks = Trek.query.filter(Trek.name.ilike(f"%{search_query}%")).all()
    else:
        # Query all trek records from the database table cleanly
        treks = Trek.query.all()
        
    return render_template("admin/admin_manage.html", treks=treks)

@admin_bp.route("/add-trek", methods=["GET", "POST"], endpoint="route_add_trek")
@admin_guard
def add_trek():
    if request.method == "POST":
        new_trek = Trek(
            name=request.form.get("trek_name"),
            location=request.form.get("location"),
            difficulty=request.form.get("difficulty"),
            duration_days=int(request.form.get("duration", 1)),
            total_slots=int(request.form.get("slots", 10)),
            available_slots=int(request.form.get("slots", 10)),
            start_date=request.form.get("start_date"),
            end_date=request.form.get("end_date"),
            status=request.form.get("status", "Open"),
            description=request.form.get("description"),
            assigned_staff_id=int(request.form.get("assigned_staff")) if request.form.get("assigned_staff") else None
        )
        db.session.add(new_trek)
        db.session.commit()
        flash("Trek added successfully!", "success")
        return redirect(url_for("admin.handle_trek_management"))
        
    staff_members = User.query.filter_by(role="staff").all()
    return render_template("admin/add_trek.html", staff_members=staff_members)

@admin_bp.route("/manage-staff", endpoint="route_manage_staff")
@admin_guard
def manage_staff():
    active_tab = request.args.get("tab", "pending")
    
    if active_tab == "pending":
        staff_list = User.query.filter_by(role="staff").filter(User.status.in_(["pending", "Pending"])).all()
    elif active_tab == "approved":
        staff_list = User.query.filter_by(role="staff").filter(User.status.in_(["approved", "active", "Approved", "Active"])).all()
    elif active_tab == "blacklisted":
        staff_list = User.query.filter_by(role="staff").filter(User.status.in_(["blacklisted", "Blacklisted"])).all()
    else:
        staff_list = []
        
    return render_template("admin/manage_staff.html", staff_list=staff_list, active_tab=active_tab)

@admin_bp.route("/staff-action/<int:sid>/<string:action>", methods=["POST"], endpoint="update_staff_status")
@admin_guard
def update_staff_status(sid, action):
    staff_member = User.query.get_or_404(sid)
    
    if action == "approve":
        staff_member.status = "approved"
        flash("Staff member approved successfully!", "success")
    elif action == "reject" or action == "blacklist":
        staff_member.status = "blacklisted"
        flash("Staff member status updated to blacklisted.", "warning")
        
    db.session.commit()
    
    tab_mapping = {"approve": "approved", "reject": "blacklisted", "blacklist": "blacklisted"}
    target_tab = tab_mapping.get(action, "pending")
    return redirect(url_for("admin.route_manage_staff", tab=target_tab))

@admin_bp.route("/users", endpoint="route_manage_users")
@admin_guard
def manage_users():
    users_list = User.query.filter_by(role="user").all()
    return render_template("admin/users.html", users=users_list)

@admin_bp.route("/bookings", endpoint="route_admin_bookings")
@admin_guard
def admin_bookings():
    bookings_data = (
        db.session.query(Booking, User, Trek)
        .join(User, Booking.user_id == User.id)
        .join(Trek, Booking.trek_id == Trek.id)
        .all()
    )
    return render_template("admin/bookings.html", bookings=bookings_data)

@admin_bp.route("/search", endpoint="route_admin_search")
@admin_guard
def admin_search():
    query = request.args.get("q", "").strip()
    treks = []
    users = []
    
    if query:
        treks = Trek.query.filter(
            (Trek.name.ilike(f"%{query}%")) | 
            (Trek.location.ilike(f"%{query}%")) | 
            (Trek.difficulty.ilike(f"%{query}%"))
        ).all()
        
        users = User.query.filter(
            (User.full_name.ilike(f"%{query}%")) | 
            (User.username.ilike(f"%{query}%")) | 
            (User.role.ilike(f"%{query}%"))
        ).all()
        
    return render_template("admin/search.html", query=query if query else None, treks=treks, users=users)

@admin_bp.route("/edit-trek/<int:trek_id>", methods=["GET", "POST"], endpoint="route_edit_trek")
@admin_guard
def edit_trek(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    
    if request.method == "POST":
        trek.name = request.form.get("trek_name")
        trek.location = request.form.get("location")
        trek.difficulty = request.form.get("difficulty")
        trek.duration_days = int(request.form.get("duration", 1))
        
        slots_val = request.form.get("slots")
        if slots_val:
            trek.total_slots = int(slots_val)
            trek.available_slots = int(slots_val)
            
        trek.start_date = request.form.get("start_date")
        trek.end_date = request.form.get("end_date")
        trek.status = request.form.get("status", "Open")
        trek.description = request.form.get("description")
        
        staff_id = request.form.get("assigned_staff")
        trek.assigned_staff_id = int(staff_id) if staff_id else None

        db.session.commit()
        flash("Trek updated successfully!", "success")
        return redirect(url_for("admin.handle_trek_management"))
        
    staff_members = User.query.filter_by(role="staff").all()
    return render_template("admin/add_trek.html", trek=trek, staff_members=staff_members)

@admin_bp.route("/delete-trek/<int:trek_id>", methods=["POST"], endpoint="route_delete_trek")
@admin_guard
def delete_trek(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    db.session.delete(trek)
    db.session.commit()
    flash(f"Trek '{trek.name}' has been deleted successfully.", "danger")
    return redirect(url_for("admin.handle_trek_management"))