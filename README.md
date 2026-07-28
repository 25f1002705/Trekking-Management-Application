# Trekfeel - Expedition & Trekking Management Portal

Trekfeel is a lightweight, role-based Flask application designed to manage adventure trekking expeditions, user bookings, staff assignments, and administrative workflows.

---

## ✨ Features

* **Role-Based Access Control (RBAC):** Distinct permissions and portals for **Administrators**, **Trek Staff**, and **Users (Trekkers)**.
* **Expedition Management:** Staff and admins can create, edit, update expedition statuses (Open, Ongoing, Completed), and manage participant rosters.
* **Streamlined Bookings:** Users can browse available tracks, view detailed itineraries, book seats with real-time slot tracking, and review booking histories without duplicates.
* **Profile Settings:** Users and staff can easily view and update their contact numbers and email addresses.
* **Database Seeding:** Includes a `seed.py` script to quickly populate development or test data.

---

## 🛠️ Tech Stack

* **Backend:** Python, Flask, Flask-SQLAlchemy, Werkzeug Security
* **Frontend:** Bootstrap 5, Jinja2 Templates, HTML5/CSS3
* **Database:** SQLite

---

## 🚀 Quick Start

1. **Clone the repository and navigate to the project folder:**
   ```bash
   git clone <your-repo-link>
   cd project