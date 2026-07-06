from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
import joblib
import pandas as pd
import os

model = joblib.load("models/salary_model.pkl")
app = Flask(__name__)

app.config["SECRET_KEY"] = "salarysense123"

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "database", "users.db")

db = SQLAlchemy(app)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)


class Prediction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    department = db.Column(db.String(100))
    experience = db.Column(db.Float)
    education = db.Column(db.String(100))
    age = db.Column(db.Integer)
    gender = db.Column(db.String(50))
    city = db.Column(db.String(100))
    salary = db.Column(db.Float)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        fullname = request.form["fullname"]
        email = request.form["email"]
        password = request.form["password"]

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return render_template("register.html", error="Email already registered")

        user = User(fullname=fullname, email=email, password=password)
        db.session.add(user)
        db.session.commit()

        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email, password=password).first()

        if user:
            session["user_id"] = user.id
            session["fullname"] = user.fullname
            return redirect(url_for("dashboard"))

        return render_template("login.html", error="Invalid Email or Password")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    total_predictions = Prediction.query.count()
    total_users = User.query.count()

    all_salaries = [p.salary for p in Prediction.query.all()]
    avg_salary = round(sum(all_salaries) / len(all_salaries), 2) if all_salaries else 0

    return render_template(
        "dashboard.html",
        total_predictions=total_predictions,
        total_users=total_users,
        avg_salary=avg_salary
    )


@app.route("/predict", methods=["GET", "POST"])
def predict():
    if "user_id" not in session:
        return redirect(url_for("login"))

    df = pd.read_csv("dataset/employee_salary_dataset.csv")

    departments = sorted(df["Department"].dropna().unique())
    cities = sorted(df["City"].dropna().unique())
    education_levels = sorted(df["Education_Level"].dropna().unique())
    genders = sorted(df["Gender"].dropna().unique())

    prediction = None

    if request.method == "POST":
        age = int(request.form["age"])
        experience = float(request.form["experience"])
        education = request.form["education"]
        gender = request.form["gender"]
        department = request.form["department"]
        city = request.form["city"]

        # Convert text values back into the same numeric codes used during training
        education_code = df["Education_Level"].astype("category").cat.categories.get_loc(education)
        gender_code = df["Gender"].astype("category").cat.categories.get_loc(gender)
        department_code = df["Department"].astype("category").cat.categories.get_loc(department)
        city_code = df["City"].astype("category").cat.categories.get_loc(city)

        # Column order MUST match train_model.py exactly:
        # Age, Experience_Years, Education_Level, Gender, Department, City
        data = pd.DataFrame({
            "Age": [age],
            "Experience_Years": [experience],
            "Education_Level": [education_code],
            "Gender": [gender_code],
            "Department": [department_code],
            "City": [city_code]
        })

        prediction = model.predict(data)[0]

        new_prediction = Prediction(
            user_id=session["user_id"],
            department=department,
            experience=experience,
            education=education,
            age=age,
            gender=gender,
            city=city,
            salary=float(prediction)
        )
        db.session.add(new_prediction)
        db.session.commit()

    return render_template(
        "predict.html",
        prediction=prediction,
        departments=departments,
        cities=cities,
        education_levels=education_levels,
        genders=genders
    )


@app.route("/history")
def history():
    if "user_id" not in session:
        return redirect(url_for("login"))

    predictions = Prediction.query.filter_by(user_id=session["user_id"]).all()
    return render_template("history.html", predictions=predictions)


@app.route("/profile")
def profile():
    if "user_id" not in session:
        return redirect(url_for("login"))

    user = User.query.get(session["user_id"])
    return render_template("profile.html", user=user)


@app.route("/settings")
def settings():
    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_template("settings.html")


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)