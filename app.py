
from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "career_genie_dev_secret_2026"

# Database connection
def get_db_connection():
    conn = sqlite3.connect("career_genie.db")
    conn.row_factory = sqlite3.Row
    return conn

# Create database and users table
def create_table():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

# Home page
@app.route("/")
def home():
    return render_template("index.html")

# Registration
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        if not name or not email or not password:
            flash("Please fill in all fields.")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.")
            return redirect(url_for("register"))

        conn = get_db_connection()

        try:
            hashed_password = generate_password_hash(password)

            conn.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (name, email, hashed_password)
            )
            conn.commit()

            flash("Registration successful! Please log in.")
            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            flash("This email is already registered.")
            return redirect(url_for("register"))

        finally:
            conn.close()

    return render_template("register.html")

# Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.")

    return render_template("login.html")

# Dashboard
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        name=session["user_name"]
    )

# Logout

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for("home"))



@app.route("/recommend", methods=["POST"])
def recommend():
    if "user_id" not in session:
        return redirect(url_for("login"))

    degree = request.form["degree"].strip()
    skills = request.form["skills"]
    interest = request.form["interest"]
    goal = request.form["goal"]

    user_skills = {
        skill.strip().lower()
        for skill in skills.split(",")
        if skill.strip()
    }

    career_catalog = [
        {
            "title": "AI Engineer",
            "category": "Artificial Intelligence",
            "skills": ["Python", "Machine Learning", "Deep Learning", "SQL"],
            "description": "Build intelligent applications using AI models and machine learning.",
            "goals": ["Get a job", "Research"],
            "roadmap": ["Advanced Python", "Machine Learning", "Deep Learning", "Build an AI project"]
        },
        {
            "title": "Machine Learning Engineer",
            "category": "Artificial Intelligence",
            "skills": ["Python", "Machine Learning", "Statistics", "TensorFlow"],
            "description": "Develop, train and deploy machine learning models.",
            "goals": ["Get a job", "Research", "Higher Studies"],
            "roadmap": ["Python", "Statistics", "Machine Learning", "Model Deployment"]
        },
        {
            "title": "Data Scientist",
            "category": "Data Science",
            "skills": ["Python", "Statistics", "Pandas", "SQL"],
            "description": "Analyze complex data and build predictive solutions.",
            "goals": ["Get a job", "Research", "Higher Studies"],
            "roadmap": ["Python", "Statistics", "Data Analysis", "Predictive Modeling"]
        },
        {
            "title": "Data Analyst",
            "category": "Data Science",
            "skills": ["SQL", "Python", "Excel", "Data Visualization"],
            "description": "Transform raw data into meaningful business insights.",
            "goals": ["Get a job"],
            "roadmap": ["Excel", "SQL", "Python", "Power BI"]
        },
        {
            "title": "Full Stack Developer",
            "category": "Web Development",
            "skills": ["HTML", "CSS", "JavaScript", "Python", "Flask", "SQL"],
            "description": "Build complete web applications, from frontend to backend.",
            "goals": ["Get a job", "Start a business"],
            "roadmap": ["HTML and CSS", "JavaScript", "Backend Development", "Full Stack Project"]
        },
        {
            "title": "Cybersecurity Analyst",
            "category": "Cybersecurity",
            "skills": ["Networking", "Linux", "Python", "Security Fundamentals"],
            "description": "Protect computer systems, networks and information from threats.",
            "goals": ["Get a job", "Research"],
            "roadmap": ["Networking", "Linux", "Security Fundamentals", "Security Labs"]
        },
        {
            "title": "Software Engineer",
            "category": "Software Development",
            "skills": ["Python", "C++", "DSA", "SQL", "System Design"],
            "description": "Design, develop and maintain reliable software applications.",
            "goals": ["Get a job", "Higher Studies", "Start a business"],
            "roadmap": ["Programming", "Data Structures and Algorithms", "Databases", "Build Projects"]
        },
        {
            "title": "Backend Developer",
            "category": "Software Development",
            "skills": ["Python", "Flask", "SQL", "API Development"],
            "description": "Build server-side applications, APIs and database systems.",
            "goals": ["Get a job", "Start a business"],
            "roadmap": ["Python", "Flask", "SQL", "REST APIs"]
        }
    ]

    matches = []

    for career in career_catalog:
        required = career["skills"]

        matched = [
            skill for skill in required
            if skill.lower() in user_skills
        ]

        missing = [
            skill for skill in required
            if skill.lower() not in user_skills
        ]

        skill_score = (len(matched) / len(required)) * 70

        interest_score = 20 if career["category"] == interest else 0

        goal_score = 10 if goal in career["goals"] else 0

        total_score = round(skill_score + interest_score + goal_score)

        matches.append({
            "title": career["title"],
            "category": career["category"],
            "description": career["description"],
            "score": total_score,
            "matched": matched,
            "missing": missing,
            "roadmap": career["roadmap"]
        })

    matches.sort(key=lambda x: x["score"], reverse=True)

    top_matches = matches[:3]

    return render_template(
        "recommendation.html",
        name=session["user_name"],
        degree=degree,
        interest=interest,
        goal=goal,
        matches=top_matches
    )



if __name__ == "__main__":
    create_table()
    app.run(debug=True)
