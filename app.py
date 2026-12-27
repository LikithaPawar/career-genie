import markdown
from markupsafe import Markup
import os
from dotenv import load_dotenv
from google import genai
from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

GEMINI_MODEL = "gemini-3.5-flash-lite"
def generate_ai_insight(degree, skills, interest, goal, matches):

    if not client:
        return "AI insights are currently unavailable. Please check the API configuration."

    prompt = f"""
    You are CareerGenie, an expert AI career counsellor.

    Student profile:
    Degree: {degree}
    Skills: {', '.join(sorted(skills))}
    Interest: {interest}
    Career goal: {goal}

    Top career recommendations from our recommendation engine:
    {matches}

    Write a personalized career guidance report containing:

    1. A short understanding of the student's profile.
    2. Why the recommended careers suit the student.
    3. The most important missing skills to learn.
   4. A personalized learning roadmap:
   - Prioritize the student's missing skills.
   - Divide learning into beginner, intermediate and advanced stages.
   - Suggest practical projects.
   - Connect the roadmap to the student's career goal.
5. One encouraging piece of career advice.
    Keep the language simple, practical and student-friendly.
    Do not change the career rankings or invent student qualifications.
    Keep the response concise.
    Keep the response concise.

IMPORTANT FORMATTING RULES:
- Use proper Markdown headings.
- Use normal bullet points starting with "- ".
- Do not escape Markdown characters with backslashes.
- Do not use unnecessary backslashes before numbers or symbols.
- Use **bold** for important career names and skills.
- Do not include website links.
    """

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

        return response.text or "AI insight could not be generated."

    except Exception as e:
        print("Gemini API Error:", e)
        return "AI insights are temporarily unavailable. Your career recommendations are still available."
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
create_table()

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

    # Convert student skills into lowercase
    user_skills = {
        skill.strip().lower()
        for skill in skills.split(",")
        if skill.strip()
    }

    degree_key = degree.lower().strip()

    # Career knowledge base
    career_catalog = [

        {
            "title": "AI Engineer",
            "category": "Artificial Intelligence",
            "skills": ["Python", "Machine Learning", "Deep Learning", "SQL"],
            "description": "Develop intelligent applications and integrate AI models into real-world products.",
            "goals": ["Get a job", "Research"],
            "degree_tags": ["aiml", "artificial intelligence", "computer science", "cse"],
            "roadmap": ["Advanced Python", "Machine Learning", "Deep Learning", "Build an AI project"]
        },

        {
            "title": "Machine Learning Engineer",
            "category": "Artificial Intelligence",
            "skills": ["Python", "Machine Learning", "Statistics", "TensorFlow"],
            "description": "Design, train and deploy machine learning models.",
            "goals": ["Get a job", "Research", "Higher Studies"],
            "degree_tags": ["aiml", "artificial intelligence", "computer science", "cse"],
            "roadmap": ["Python", "Statistics", "Machine Learning", "Model Deployment"]
        },

        {
            "title": "Data Scientist",
            "category": "Data Science",
            "skills": ["Python", "Statistics", "Pandas", "SQL"],
            "description": "Discover insights from data and develop predictive solutions.",
            "goals": ["Get a job", "Research", "Higher Studies"],
            "degree_tags": ["aiml", "computer science", "cse", "data science"],
            "roadmap": ["Python", "Statistics", "Data Analysis", "Predictive Modeling"]
        },

        {
            "title": "Data Analyst",
            "category": "Data Science",
            "skills": ["SQL", "Python", "Excel", "Data Visualization"],
            "description": "Transform data into useful business insights and reports.",
            "goals": ["Get a job"],
            "degree_tags": ["aiml", "computer science", "cse", "data science"],
            "roadmap": ["Excel", "SQL", "Python", "Power BI"]
        },

        {
            "title": "AI Product Developer",
            "category": "Artificial Intelligence",
            "skills": ["Python", "Machine Learning", "API Development", "Flask", "Product Design"],
            "description": "Create AI-powered applications and products that solve real-world problems.",
            "goals": ["Get a job", "Start a business"],
            "degree_tags": ["aiml", "artificial intelligence", "computer science", "cse"],
            "roadmap": ["Python and AI Fundamentals", "Machine Learning", "API Development", "Build an AI Product"]
        },

        {
            "title": "AI Startup Founder",
            "category": "Artificial Intelligence",
            "skills": ["Python", "AI Fundamentals", "Product Development", "Business Strategy", "API Development"],
            "description": "Build an AI-based business by identifying problems and developing intelligent products and services.",
            "goals": ["Start a business"],
            "degree_tags": ["aiml", "artificial intelligence", "computer science", "cse"],
            "roadmap": ["Learn AI Fundamentals", "Identify a Real-World Problem", "Build an AI MVP", "Validate and Launch Your Product"]
        },

        {
            "title": "AI Solutions Developer",
            "category": "Artificial Intelligence",
            "skills": ["Python", "Machine Learning", "API Development", "SQL", "Problem Solving"],
            "description": "Develop customized AI solutions and automation systems for businesses.",
            "goals": ["Get a job", "Start a business"],
            "degree_tags": ["aiml", "artificial intelligence", "computer science", "cse"],
            "roadmap": ["Python", "Machine Learning", "API Development", "Develop Business AI Solutions"]
        },

        {
            "title": "Full Stack Developer",
            "category": "Web Development",
            "skills": ["HTML", "CSS", "JavaScript", "Python", "Flask", "SQL"],
            "description": "Build complete web applications with frontend and backend technologies.",
            "goals": ["Get a job", "Start a business"],
            "degree_tags": ["computer science", "cse", "aiml", "it"],
            "roadmap": ["HTML and CSS", "JavaScript", "Backend Development", "Full Stack Project"]
        },

        {
            "title": "Cybersecurity Analyst",
            "category": "Cybersecurity",
            "skills": ["Networking", "Linux", "Python", "Security Fundamentals"],
            "description": "Protect applications, networks and systems from security threats.",
            "goals": ["Get a job", "Research"],
            "degree_tags": ["computer science", "cse", "aiml", "it"],
            "roadmap": ["Networking", "Linux", "Security Fundamentals", "Security Labs"]
        },

        {
            "title": "Software Engineer",
            "category": "Software Development",
            "skills": ["Python", "C++", "DSA", "SQL", "System Design"],
            "description": "Design and develop reliable software applications.",
            "goals": ["Get a job", "Higher Studies", "Start a business"],
            "degree_tags": ["computer science", "cse", "aiml", "it"],
            "roadmap": ["Programming", "Data Structures and Algorithms", "Databases", "Build Projects"]
        },

        {
            "title": "Backend Developer",
            "category": "Software Development",
            "skills": ["Python", "Flask", "SQL", "API Development"],
            "description": "Develop server-side applications, APIs and database systems.",
            "goals": ["Get a job", "Start a business"],
            "degree_tags": ["computer science", "cse", "aiml", "it"],
            "roadmap": ["Python", "Flask", "SQL", "REST APIs"]
        }
    ]

    matches = []

    for career in career_catalog:

        required = career["skills"]

        # Find skills the student already knows
        matched = [
            skill for skill in required
            if skill.lower() in user_skills
        ]

        # Find skills the student needs to learn
        missing = [
            skill for skill in required
            if skill.lower() not in user_skills
        ]

        # Calculate individual scores
        skill_score = (len(matched) / len(required)) * 55

        interest_score = 25 if career["category"] == interest else 0

        goal_score = 15 if goal in career["goals"] else 0

        degree_score = 5 if degree_key in career["degree_tags"] else 0

        # Calculate final score
        total_score = round(
            skill_score + interest_score + goal_score + degree_score
        )

        matches.append({
            "title": career["title"],
            "category": career["category"],
            "description": career["description"],
            "score": total_score,
            "matched": matched,
            "missing": missing,
            "roadmap": career["roadmap"]
        })

    # Rank careers by relevance
       # Rank careers by relevance
    matches.sort(key=lambda x: x["score"], reverse=True)

    top_matches = matches[:3]

    ai_insight = generate_ai_insight(
        degree,
        user_skills,
        interest,
        goal,
        top_matches
    )

    ai_insight_html = Markup(
        markdown.markdown(ai_insight)
    )

    return render_template(
        "recommendation.html",
        name=session["user_name"],
        degree=degree,
        interest=interest,
        goal=goal,
        matches=top_matches,
        ai_insight=ai_insight_html
    )


if __name__ == "__main__":
    create_table()
    app.run(debug=True)