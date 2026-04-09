from flask import Flask, render_template, request, redirect, session, url_for
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "super-secret-key-change-in-production")

# Database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db = SQLAlchemy(app)

# Admin login (ควรย้ายไป env ใน production)
ADMIN_USER = os.getenv("ADMIN_USER", "Homefour1")
ADMIN_PASS = os.getenv("ADMIN_PASS", "love123Pi")

# Model
class Customer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200))
    phone = db.Column(db.String(50))
    email = db.Column(db.String(200))
    customer_type = db.Column(db.String(50))
    note = db.Column(db.Text)

# สร้าง DB ครั้งแรก
with app.app_context():
    db.create_all()

# หน้า Form
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        new_customer = Customer(
            name=request.form["name"],
            phone=request.form["phone"],
            email=request.form["email"],
            customer_type=request.form["customer_type"],
            note=request.form["note"]
        )
        db.session.add(new_customer)
        db.session.commit()
        return redirect("/")

    return render_template("index.html")

# Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form["username"]
        password = request.form["password"]

        if user == ADMIN_USER and password == ADMIN_PASS:
            session["admin"] = True
            return redirect("/dashboard")

    return render_template("login.html")

# Dashboard
@app.route("/dashboard")
def dashboard():
    if not session.get("admin"):
        return redirect("/login")

    search = request.args.get("search", "")
    if search:
        customers = Customer.query.filter(Customer.name.contains(search)).all()
    else:
        customers = Customer.query.all()

    return render_template("dashboard.html", customers=customers)

# Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=True, port='80808', host='0.0.0.0')

# For Vercel deployment
application = app