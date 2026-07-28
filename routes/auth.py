from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/", methods=["GET"], endpoint="index")
def index():
    # Renders your main landing page (index.html)
    return render_template("index.html")

@auth_bp.route("/login-portal", endpoint="login_portal")
def login_portal():
    # Renders the role-selection and rules/legend page (role_select.html)
    return render_template("authorization/role_select.html")

@auth_bp.route("/login", methods=["GET", "POST"], endpoint="login")
def login():
    # Safely pull the role parameter passed from the role selection card
    selected_role = request.args.get("role", "user")

    # If a POST request comes in, process credentials
    if request.method == "POST":
        uname = request.form.get("username", "").strip()
        pwd = request.form.get("password", "")

        user = User.query.filter_by(username=uname).first()
        
        if user and check_password_hash(user.password, pwd):
            # Check if account is blacklisted
            if user.status and user.status.lower() == "blacklisted":
                flash("Your account has been blacklisted. Contact admin.", "danger")
                return redirect(url_for("auth.login", role=selected_role))

            # Strict Role Validation: Ensure database role matches the selected role portal
            if user.role != selected_role:
                flash(f"Access denied! This account does not possess '{selected_role}' privileges.", "danger")
                return redirect(url_for("auth.login", role=selected_role))

            # Store active user properties securely in the session dictionary
            session["user_id"] = user.id
            session["role"] = user.role
            session["username"] = user.username
            session["full_name"] = user.full_name
            
            flash("Login successful!", "success")
            
            # Direct database-driven redirection mapping
            if user.role == "admin":
                return redirect(url_for("admin.route_admin_dashboard"))
            elif user.role == "staff":
                return redirect(url_for("staff.staff_dashboard"))
            else:
                return redirect(url_for("user.user_dashboard"))
                
        flash("Invalid username or password.", "danger")
        return redirect(url_for("auth.login", role=selected_role))

    # GET Request: Always render the login page cleanly
    return render_template("authorization/login.html", selected_role=selected_role)

@auth_bp.route("/register", methods=["GET", "POST"], endpoint="register")
def register():
    # Capture role context from query parameters
    selected_role = request.args.get("role", "user")

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not full_name or not username or not password:
            flash("All fields are required.", "danger")
            return redirect(url_for("auth.register", role=selected_role))

        if User.query.filter_by(username=username).first():
            flash("Username already taken.", "danger")
            return redirect(url_for("auth.register", role=selected_role))

        # Staff accounts require admin approval before becoming active
        account_status = "Pending" if selected_role == "staff" else "active"

        new_user = User(
            full_name=full_name,
            username=username,
            password=generate_password_hash(password),
            role=selected_role,
            status=account_status
        )
        db.session.add(new_user)
        db.session.commit()

        if selected_role == "staff":
            flash("Staff registration submitted! Awaiting Admin approval to log in.", "warning")
        else:
            flash("Registration successful! Please log in.", "success")
            
        return redirect(url_for("auth.login", role=selected_role))

    return render_template("authorization/register.html", selected_role=selected_role)

@auth_bp.route("/logout", endpoint="logout")
def logout():
    # Clear session variables and route back to index landing page
    session.clear()
    flash("Logged out successfully.", "info")
    return redirect(url_for("auth.index"))