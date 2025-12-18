from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
from datetime import date

app = Flask(__name__)
DB = "qadaa.db"
PRAYERS = ["fajr", "dhuhr", "asr", "maghrib", "isha"]

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/")
def index():
    db = get_db()
    cur = db.cursor()

    people = cur.execute("SELECT id, name FROM person").fetchall()
    data = []

    for person in people:
        counters = {}
        goals = {}

        for p in PRAYERS:
            counters[p] = cur.execute(
                "SELECT COALESCE(SUM(amount),0) FROM prayer_log WHERE person_id=? AND prayer=?",
                (person["id"], p)
            ).fetchone()[0]

            g = cur.execute(
                "SELECT target FROM goal WHERE person_id=? AND prayer=?",
                (person["id"], p)
            ).fetchone()
            goals[p] = g[0] if g else 0

        data.append({
            "id": person["id"],
            "name": person["name"],
            "counters": counters,
            "goals": goals
        })

    return render_template("index.html", people=data, prayers=PRAYERS)

@app.route("/update", methods=["POST"])
def update():
    db = get_db()
    db.execute(
        "INSERT INTO prayer_log (person_id, prayer, date, amount) VALUES (?,?,?,?)",
        (
            request.form["person_id"],
            request.form["prayer"],
            date.today().isoformat(),
            int(request.form.get("amount", 1))
        )
    )
    db.commit()
    return redirect(url_for("index"))

@app.route("/calendar/<int:person_id>")
def calendar(person_id):
    db = get_db()
    rows = db.execute(
        "SELECT date, SUM(amount) FROM prayer_log WHERE person_id=? GROUP BY date",
        (person_id,)
    ).fetchall()

    return jsonify({row[0]: row[1] for row in rows})

@app.route("/settings", methods=["GET", "POST"])
def settings():
    db = get_db()
    cur = db.cursor()

    if request.method == "POST":
        if "new_person" in request.form:
            name = request.form["name"]
            cur.execute("INSERT INTO person (name) VALUES (?)", (name,))
            pid = cur.lastrowid
            for p in PRAYERS:
                cur.execute(
                    "INSERT INTO goal (person_id, prayer, target) VALUES (?,?,0)",
                    (pid, p)
                )

        if "goal_update" in request.form:
            cur.execute(
                "UPDATE goal SET target=? WHERE person_id=? AND prayer=?",
                (request.form["target"], request.form["person_id"], request.form["prayer"])
            )

        db.commit()
        return redirect(url_for("settings"))

    people = cur.execute("SELECT id, name FROM person").fetchall()
    return render_template("settings.html", people=people, prayers=PRAYERS)

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5002, debug=True)
