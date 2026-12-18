from flask import Flask, request, redirect, render_template_string, jsonify
import sqlite3
from contextlib import closing
from pathlib import Path


app = Flask(__name__)


DB = Path(__file__).with_name("donors.db")
GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
STATUSES = ["Available", "Not Available"]


DONORS = [
    ("Arjun Rao", "O+", "Mysuru", "90000 10001", "Available"),
    ("Meena Gowda", "A+", "Mysuru", "90000 10002", "Available"),
    ("Kiran Shetty", "B+", "Bengaluru", "90000 10003", "Not Available"),
    ("Divya Nair", "O-", "Mysuru", "90000 10004", "Available"),
    ("Rahul Patil", "AB+", "Mandya", "90000 10005", "Available"),
    ("Sneha Reddy", "A-", "Bengaluru", "90000 10006", "Available"),
    ("Manoj Hegde", "B-", "Hassan", "90000 10007", "Not Available"),
    ("Pooja Iyer", "O+", "Bengaluru", "90000 10008", "Available"),
    ("Suresh Babu", "A+", "Mandya", "90000 10009", "Not Available"),
    ("Anitha Kumar", "B+", "Mysuru", "90000 10010", "Available"),
    ("Vinay Gowda", "O+", "Hassan", "90000 10011", "Available"),
    ("Lakshmi Devi", "AB-", "Mysuru", "90000 10012", "Available"),
    ("Harish Naik", "A+", "Bengaluru", "90000 10013", "Available"),
    ("Rekha Joshi", "O+", "Mandya", "90000 10014", "Not Available"),
    ("Imran Pasha", "B+", "Hassan", "90000 10015", "Available"),
]


def query(sql, args=()):
    with closing(sqlite3.connect(DB)) as db, db:
        return db.execute(sql, args).fetchall()


def init_db():
    query("CREATE TABLE IF NOT EXISTS donors ("
          "id INTEGER PRIMARY KEY, name TEXT NOT NULL, "
          "blood_group TEXT NOT NULL, location TEXT NOT NULL, "
          "phone TEXT NOT NULL, available TEXT NOT NULL)")
    if query("SELECT COUNT(*) FROM donors")[0][0] == 0:
        with closing(sqlite3.connect(DB)) as db, db:
            db.executemany(
                "INSERT INTO donors(name, blood_group, location, phone, "
                "available) VALUES (?, ?, ?, ?, ?)", DONORS)


def find_donors(group, location):
    sql, args = "SELECT * FROM donors WHERE 1=1", []
    if group in GROUPS:
        sql += " AND blood_group=?"
        args.append(group)
    if location:
        sql += " AND location=?"
        args.append(location)
    return query(sql + " ORDER BY id", args)


PAGE = """<!doctype html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Blood Donor Directory</title>
<style>
  body { font-family: "Times New Roman", serif; margin: 24px;
         background: #f5f6f8; color: #1b1f2a; }
  header { background: #8b1e2d; color: white; padding: 16px;
           border-radius: 8px; }
  .cards { display: flex; gap: 12px; margin: 16px 0; }
  .card { flex: 1; background: white; padding: 12px;
          border-radius: 8px; }
  .card b { display: block; font-size: 28px; }
  table { width: 100%; border-collapse: collapse; background: white; }
  th, td { padding: 8px; border-bottom: 1px solid #ddd;
           text-align: left; }
  .yes { color: #137333; }
  .no { color: #b3261e; }
</style>
<header><h1>Cloud-Based Blood Donor Directory</h1></header>
<div class="cards">
  <div class="card">Total donors<b>{{ total }}</b></div>
  <div class="card">Available<b>{{ ready }}</b></div>
  <div class="card">Not available<b>{{ total - ready }}</b></div>
</div>
<form method="get">
  <select name="blood_group">
    <option value="">All groups</option>
    {% for g in groups %}
    <option {{ 'selected' if g == group }}>{{ g }}</option>
    {% endfor %}
  </select>
  <select name="location">
    <option value="">All locations</option>
    {% for l in locations %}
    <option {{ 'selected' if l == location }}>{{ l }}</option>
    {% endfor %}
  </select>
  <button>Search</button>
  <a href="/">Reset</a>
</form>
<p>{{ rows|length }} donor(s) found</p>
{% if rows %}
<table>
  <tr><th>ID</th><th>Name</th><th>Group</th><th>Location</th>
      <th>Phone</th><th>Availability</th><th>Action</th></tr>
  {% for r in rows %}
  {% set new = 'Not Available' if r[5] == 'Available' else 'Available' %}
  <tr>
    <td>{{ r[0] }}</td><td>{{ r[1] }}</td><td>{{ r[2] }}</td>
    <td>{{ r[3] }}</td><td>{{ r[4] }}</td>
    <td class="{{ 'yes' if r[5] == 'Available' else 'no' }}">
      {{ r[5] }}</td>
    <td>
      <form method="post" action="/update/{{ r[0] }}">
        <input type="hidden" name="available" value="{{ new }}">
        <input type="hidden" name="group" value="{{ group }}">
        <input type="hidden" name="location" value="{{ location }}">
        <button>Mark {{ new }}</button>
      </form>
    </td>
  </tr>
  {% endfor %}
</table>
{% else %}
<p>No matching donors found.</p>
{% endif %}
"""


@app.get("/")


def home():
    group = request.args.get("blood_group", "")
    location = request.args.get("location", "")
    total, ready = query(
        "SELECT COUNT(*), SUM(available='Available') FROM donors")[0]
    locations = [r[0] for r in query(
        "SELECT DISTINCT location FROM donors ORDER BY 1")]
    return render_template_string(
        PAGE, rows=find_donors(group, location), groups=GROUPS,
        locations=locations, group=group, location=location,
        total=total, ready=ready)


@app.post("/update/<int:donor_id>")


def update(donor_id):
    status = request.form.get("available")
    if status not in STATUSES:
        return "Invalid status", 400
    query("UPDATE donors SET available=? WHERE id=?", (status, donor_id))
    return redirect(app.url_for(
        "home", blood_group=request.form.get("group", ""),
        location=request.form.get("location", "")))


@app.get("/api/health")


def health():
    return jsonify(status="ok", database=DB.name)


init_db()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
