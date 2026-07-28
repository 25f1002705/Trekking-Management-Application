from flask import Flask, session, g
from models import db, User
from routes import auth_bp, admin_bp, staff_bp, user_bp
from werkzeug.security import generate_password_hash
# from routes import api_bp  # Uncomment later if you create it

app = Flask(__name__)
app.config["SECRET_KEY"] = "trekking-app-key-2026"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///trekking.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()

    admin_exists = User.query.filter_by(role="admin").first()
    if not admin_exists:
        root_admin = User(
            full_name="System Administrator",
            username="admin",
            email="admin@trekfeel.com",
            password=generate_password_hash("admin123"),
            role="admin",
            status="active"
        )
        db.session.add(root_admin)
        db.session.commit()

# Registering available blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(staff_bp)
app.register_blueprint(user_bp)
# app.register_blueprint(api_bp)

@app.before_request
def load_user():
    g.user = None
    if "user_id" in session:
        g.user = User.query.get(session["user_id"])

if __name__ == "__main__":
    app.run(debug=True, port=5000)