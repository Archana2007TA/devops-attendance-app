import os
import sys
import json
import re
from datetime import datetime
from flask import Flask, request, render_template_string, jsonify
from pymongo import MongoClient

app = Flask(__name__)

# Read environment variables passed via Docker (-e or Compose)
MONGO_URI = os.environ.get("MONGO_URI", "mongodb://admin:qwerty@mongo:27017/")
APP_ENV = os.environ.get("APP_ENV", "Development")

client = MongoClient(MONGO_URI)
db = client["college_db"]
attendance_col = db["attendance"]

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>DevOps Attendance & Container Monitor</title>
    <style>
        body { font-family: Arial, sans-serif; background: #121212; color: #e0e0e0; max-width: 800px; margin: 40px auto; padding: 20px; }
        .card { background: #1e1e1e; padding: 20px; border-radius: 8px; margin-bottom: 20px; border: 1px solid #333; }
        input, select, button { padding: 10px; margin: 5px 0; border-radius: 4px; border: 1px solid #444; background: #2c2c2c; color: #fff; }
        button { background: #007acc; cursor: pointer; font-weight: bold; }
        table { width: 100%; border-collapse: collapse; margin-top: 15px; }
        th, td { border: 1px solid #333; padding: 10px; text-align: left; }
        code { color: #4ec9b0; }
    </style>
</head>
<body>
    <h1>College Attendance & Docker Monitor</h1>
    
    <div class="card">
        <h3>Container System Info (via Python os & sys)</h3>
        <p><strong>Environment:</strong> <code>{{ env }}</code> | <strong>Container Hostname:</strong> <code>{{ hostname }}</code></p>
        <p><strong>Python Version:</strong> <code>{{ py_ver }}</code> | <strong>OS Platform:</strong> <code>{{ platform }}</code></p>
    </div>

    <div class="card">
        <h3>Mark Attendance</h3>
        <form method="POST" action="/add">
            <input type="text" name="name" placeholder="Student Name" required>
            <input type="text" name="usn" placeholder="USN (e.g., R24AI001)" required>
            <select name="status">
                <option value="Present">Present</option>
                <option value="Absent">Absent</option>
            </select>
            <button type="submit">Save Record</button>
        </form>
    </div>

    <div class="card">
        <h3>Attendance Records (Persisted in MongoDB Volume)</h3>
        <table>
            <tr><th>USN</th><th>Name</th><th>Status</th><th>Timestamp</th></tr>
            {% for r in records %}
            <tr>
                <td>{{ r.usn }}</td>
                <td>{{ r.name }}</td>
                <td>{{ r.status }}</td>
                <td>{{ r.timestamp }}</td>
            </tr>
            {% endfor %}
        </table>
    </div>
</body>
</html>
"""

@app.route("/")
def index():
    records = list(attendance_col.find({}, {"_id": 0}))
    return render_template_string(
        HTML_PAGE,
        env=APP_ENV,
        hostname=os.uname().nodename if hasattr(os, "uname") else os.environ.get("HOSTNAME", "container"),
        py_ver=sys.version.split()[0],
        platform=sys.platform,
        records=records
    )

@app.route("/add", methods=["POST"])
def add_attendance():
    name = request.form.get("name", "").strip()
    usn = request.form.get("usn", "").strip().upper()
    status = request.form.get("status", "Present")

    # Use regex (re) to validate USN format
    if not re.match(r"^[A-Z0-9]{4,12}$", usn):
        print(f"[ERROR] Invalid USN attempted: {usn}", flush=True)
        return "Invalid USN format! Use alphanumeric characters only.", 400

    record = {
        "name": name,
        "usn": usn,
        "status": status,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    attendance_col.insert_one(record)
    # Log JSON output for 'docker logs' inspection
    print(f"[INFO] Saved record: {json.dumps(record, default=str)}", flush=True)
    return '<script>window.location.href="/";</script>'

@app.route("/api/records")
def api_records():
    return jsonify(list(attendance_col.find({}, {"_id": 0})))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)