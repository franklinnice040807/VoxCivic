from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "voxcivic_secret_key"

# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("index.html")


# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        fullname = request.form["fullname"]
        email = request.form["email"]
        phone = request.form["phone"]
        district = request.form["district"]
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if password != confirm_password:
            return "Passwords do not match!"

        conn = sqlite3.connect("civictrack.db")
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO users
                (fullname, email, phone, district, password)
                VALUES (?, ?, ?, ?, ?)
            """, (fullname, email, phone, district, password))

            conn.commit()

        except sqlite3.IntegrityError:
            conn.close()
            return "Email already exists!"

        conn.close()

        return redirect("/login")

    return render_template("register.html")


# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("civictrack.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        )

        user = cursor.fetchone()

        conn.close()

        if user:
            session["user"] = user[1]      # Full Name
            session["email"] = user[2]     # Email

            return redirect("/dashboard")

        else:
            return "Invalid email or password!"

    return render_template("login.html")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/login")

    return render_template(
        "dashboard.html",
        username=session["user"]
    )


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")


# ---------------- SUBMIT COMPLAINT ----------------
@app.route("/submit", methods=["GET", "POST"])
def submit():

    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":

        category = request.form["category"]
        location = request.form["location"]
        title = request.form["title"]
        description = request.form["description"]

        conn = sqlite3.connect("civictrack.db")
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO complaints
            (fullname, category, location, title, description)
            VALUES (?, ?, ?, ?, ?)
        """, (
            session["user"],
            category,
            location,
            title,
            description
        ))

        conn.commit()
        conn.close()

        return redirect("/complaints")

    return render_template("submit_complaint.html")


# ---------------- MY COMPLAINTS ----------------
@app.route("/complaints")
def complaints():

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("civictrack.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, category, location, title, status
        FROM complaints
        WHERE fullname=?
        ORDER BY id DESC
    """, (session["user"],))

    complaints = cursor.fetchall()

    conn.close()

    return render_template(
        "my_complaints.html",
        complaints=complaints
    )


if __name__ == "__main__":
    app.run(debug=True)