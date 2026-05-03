print("RUNNING THIS FILE >>> app.py")
print("RUNNING THIS FILE >>> app.py")
import cloudinary
import cloudinary.uploader
import os
cloudinary.config(
    cloud_name="dkkic7vac",
    api_key="436999832942195",
    api_secret="ptZwkMQ-I4RfgSTQKzh7uo3J3O8"
)
# ============================================================
#  FACE RECOGNITION ATTENDANCE SYSTEM
#  app.py  —  Flask Backend
# ============================================================

from flask import (Flask, render_template, request, redirect,
                   url_for, session, flash, jsonify, send_file)
import sqlite3, os, base64, pickle, json
from datetime import datetime, date, timedelta
from functools import wraps

app = Flask(__name__)
app.secret_key = 'facenet_secret_key_2024'

DB_PATH       = 'database.db'
DATASET_PATH  = 'dataset'
ENCODINGS_PATH = 'encodings.pkl'

os.makedirs(DATASET_PATH, exist_ok=True)

# ── Database Init ────────────────────────────────────────────
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.executescript('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            student_id TEXT UNIQUE NOT NULL,
            department TEXT,
            email TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            student_id TEXT,
            department TEXT,
            date TEXT,
            time TEXT,
            status TEXT DEFAULT "PRESENT"
        );
        CREATE TABLE IF NOT EXISTS unknown_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_path TEXT,
            detected_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
    ''')
    conn.commit()
    conn.close()

# ── Auth Decorator ───────────────────────────────────────────
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin'):
            flash('Please login first', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

# ── Helper: Get Stats ────────────────────────────────────────
def get_stats():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    today = date.today().isoformat()
    week_start = (date.today() - timedelta(days=7)).isoformat()
    stats = {
        'today':   c.execute("SELECT COUNT(*) FROM attendance WHERE date=?", (today,)).fetchone()[0],
        'week':    c.execute("SELECT COUNT(*) FROM attendance WHERE date>=?", (week_start,)).fetchone()[0],
        'total':   c.execute("SELECT COUNT(*) FROM students").fetchone()[0],
        'unknown': c.execute("SELECT COUNT(*) FROM attendance WHERE status='UNKNOWN' AND date=?", (today,)).fetchone()[0],
        'rate':    0
    }
    total_att = c.execute("SELECT COUNT(*) FROM attendance WHERE status='PRESENT'").fetchone()[0]
    if stats['total'] > 0:
        stats['rate'] = round((total_att / max(stats['total'], 1)) * 100, 1)
    conn.close()
    return stats

# ── Routes ───────────────────────────────────────────────────

@app.route('/')
def index():
    stats = get_stats()
    return render_template('index.html', stats=stats)

# ── Admin Login ──────────────────────────────────────────────
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        # Simple auth — replace with hashed passwords in production
        if username == 'admin' and password == 'admin123':
            session['admin'] = True
            flash('Welcome back, Admin!', 'success')
            return redirect(url_for('index'))
        return render_template('login.html', error='Invalid credentials')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully', 'info')
    return redirect(url_for('index'))

# ── Register Face ────────────────────────────────────────────
@app.route('/register')
@login_required
def register():
    return render_template('register.html')

@app.route('/capture_photo', methods=['POST'])
@login_required
def capture_photo():
    print("CAPTURE API CALLED")
    # Save base64 photo from webcam to dataset folder.
    name      = request.form.get('name', 'unknown').strip()
    student_id = request.form.get('id', 'unknown').strip()
    dept      = request.form.get('dept', '').strip()
    count     = request.form.get('count', '0')
    photo_b64 = request.form.get('photo', '')

    if not photo_b64:
        return jsonify({'success': False, 'error': 'No photo data'})

    # Decode and save
    person_dir = os.path.join(DATASET_PATH, f"{student_id}_{name.replace(' ','_')}")
    os.makedirs(person_dir, exist_ok=True)

    photo_data = base64.b64decode(photo_b64.split(',')[1] if ',' in photo_b64 else photo_b64)
    filepath = os.path.join(person_dir, f"photo_{count}.jpg")
    with open(filepath, 'wb') as f:
        f.write(photo_data)
        print("Uploading file:", filepath)
        print("File exists:", os.path.exists(filepath))

    image_url = None
    try:
        result = cloudinary.uploader.upload(filepath)
        print("Cloudinary upload result:", result)
        image_url = result.get("secure_url")
        print("Image URL:", image_url)
    except Exception as e:
        print("Cloudinary upload error:", e)
        image_url = None

    # Save student to DB if first photo
    if count == '1':
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        try:
            c.execute("INSERT OR IGNORE INTO students (name, student_id, department) VALUES (?,?,?)",
                      (name, student_id, dept))
            conn.commit()
        except Exception:
            pass
        conn.close()

    return jsonify({'success': True, 'saved': filepath, 'count': count, 'image_url': image_url})

@app.route('/train')
@login_required
def train_route():
    """Trigger model training."""
    try:
        import subprocess
        subprocess.Popen(['python', 'train_model.py'])
        flash('Model training started! This may take a few minutes.', 'success')
    except Exception as e:
        flash(f'Training error: {str(e)}', 'danger')
    return redirect(url_for('register'))

# ── Live Recognition ─────────────────────────────────────────
@app.route('/recognize')
def recognize():
    stats = get_stats()
    conn  = sqlite3.connect(DB_PATH)
    c     = conn.cursor()
    recent = c.execute(
        "SELECT name, time FROM attendance WHERE date=? ORDER BY id DESC LIMIT 5",
        (date.today().isoformat(),)
    ).fetchall()
    conn.close()
    recent_logs = [{'name': r[0], 'time': r[1]} for r in recent]
    return render_template('recognize.html', stats=stats, recent_logs=recent_logs)

@app.route('/recognize_frame', methods=['POST'])
def recognize_frame():
    """Receive a webcam frame and run face recognition."""
    data = request.get_json()
    frame_b64 = data.get('frame', '')

    # Import recognition libraries
    try:
        import face_recognition, cv2, numpy as np

        # Decode frame
        img_data = base64.b64decode(frame_b64.split(',')[1] if ',' in frame_b64 else frame_b64)
        nparr    = np.frombuffer(img_data, np.uint8)
        frame    = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        rgb      = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Load encodings
        if not os.path.exists(ENCODINGS_PATH):
            return jsonify({'recognized': False, 'error': 'Model not trained yet'})

        with open(ENCODINGS_PATH, 'rb') as f:
            data_enc = pickle.load(f)

        face_locs = face_recognition.face_locations(rgb)
        face_encs = face_recognition.face_encodings(rgb, face_locs)

        today_str = date.today().isoformat()
        time_str  = datetime.now().strftime('%H:%M:%S')

        for enc in face_encs:
            matches = face_recognition.compare_faces(data_enc['encodings'], enc, tolerance=0.65)

            distances = face_recognition.face_distance(data_enc['encodings'], enc)

            if True in matches:
                best_idx  = distances.argmin()
                name      = data_enc['names'][best_idx]
                sid       = data_enc['ids'][best_idx]
                dept      = data_enc['depts'][best_idx]
                confidence = round((1 - distances[best_idx]) * 100, 1)

                # Prevent duplicate attendance
                conn = sqlite3.connect(DB_PATH)
                c    = conn.cursor()
                existing = c.execute(
                    "SELECT id FROM attendance WHERE student_id=? AND date=?",
                    (sid, today_str)
                ).fetchone()
                if not existing:
                    c.execute(
                        "INSERT INTO attendance (name, student_id, department, date, time, status) VALUES (?,?,?,?,?,?)",
                        (name, sid, dept, today_str, time_str, 'PRESENT')
                    )
                    conn.commit()
                today_count = c.execute(
                    "SELECT COUNT(*) FROM attendance WHERE date=? AND status='PRESENT'", (today_str,)
                ).fetchone()[0]
                conn.close()

                return jsonify({
                    'recognized': True, 'name': name, 'student_id': sid,
                    'confidence': confidence, 'today_count': today_count
                })
            else:
                # Unknown face — log it
                conn = sqlite3.connect(DB_PATH)
                c    = conn.cursor()
                c.execute("INSERT INTO attendance (name, student_id, date, time, status) VALUES (?,?,?,?,?)",
                          ('Unknown', 'N/A', today_str, time_str, 'UNKNOWN'))
                conn.commit()
                conn.close()
                return jsonify({'recognized': False})

        return jsonify({'recognized': False})

    except ImportError:
        # face_recognition not installed — return mock data for demo
        return jsonify({'recognized': False, 'error': 'face_recognition library not installed'})
    except Exception as e:
        return jsonify({'recognized': False, 'error': str(e)})

# ── Attendance Log ───────────────────────────────────────────
@app.route('/attendance')
def attendance():
    conn = sqlite3.connect(DB_PATH)
    c    = conn.cursor()
    date_from = request.args.get('date_from', '')
    date_to   = request.args.get('date_to', '')
    query = "SELECT name, student_id, department, date, time, status FROM attendance WHERE 1=1"
    params = []
    if date_from: query += " AND date >= ?"; params.append(date_from)
    if date_to:   query += " AND date <= ?"; params.append(date_to)
    query += " ORDER BY id DESC LIMIT 200"
    rows = c.execute(query, params).fetchall()
    conn.close()
    logs = [{'name': r[0], 'student_id': r[1], 'department': r[2],
             'date': r[3], 'time': r[4], 'status': r[5]} for r in rows]
    stats = get_stats()
    return render_template('attendance.html', logs=logs, stats=stats)

# ── Report Page ──────────────────────────────────────────────
@app.route('/report')
def report():
    stats = get_stats()
    conn  = sqlite3.connect(DB_PATH)
    c     = conn.cursor()
    # Weekly chart data
    chart_data = []
    for i in range(6, -1, -1):
        d = (date.today() - timedelta(days=i)).isoformat()
        cnt = c.execute("SELECT COUNT(*) FROM attendance WHERE date=? AND status='PRESENT'", (d,)).fetchone()[0]
        chart_data.append(cnt)
    conn.close()
    return render_template('report.html', stats=stats, chart_data=chart_data)

# ── Export CSV ───────────────────────────────────────────────
@app.route('/export/csv')
def export_csv():
    import csv, io
    conn = sqlite3.connect(DB_PATH)
    c    = conn.cursor()
    rows = c.execute("SELECT name, student_id, department, date, time, status FROM attendance ORDER BY date DESC").fetchall()
    conn.close()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Name', 'Student ID', 'Department', 'Date', 'Time', 'Status'])
    writer.writerows(rows)
    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode()),
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'attendance_{date.today()}.csv'
    )

# ── Export PDF ───────────────────────────────────────────────
@app.route('/export/pdf')
def export_pdf():
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
        from reportlab.lib.styles import getSampleStyleSheet
        import io

        conn = sqlite3.connect(DB_PATH)
        c    = conn.cursor()
        rows = c.execute("SELECT name, student_id, department, date, time, status FROM attendance ORDER BY date DESC LIMIT 100").fetchall()
        conn.close()

        buffer = io.BytesIO()
        doc    = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        elements = [Paragraph(f'Attendance Report — {date.today()}', styles['Title'])]

        table_data = [['Name', 'ID', 'Dept', 'Date', 'Time', 'Status']] + [list(r) for r in rows]
        t = Table(table_data)
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0088aa')),
            ('TEXTCOLOR',  (0,0), (-1,0), colors.white),
            ('FONTNAME',   (0,0), (-1,0), 'Helvetica-Bold'),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f0f8ff')]),
            ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ]))
        elements.append(t)
        doc.build(elements)
        buffer.seek(0)
        return send_file(buffer, mimetype='application/pdf', as_attachment=True,
                         download_name=f'attendance_{date.today()}.pdf')
    except ImportError:
        flash('reportlab not installed. Run: pip install reportlab', 'danger')
        return redirect(url_for('report'))


# ── Run ──────────────────────────────────────────────────────
if __name__ == '__main__':
    init_db()
    print("✓ Database initialized")
    print("✓ Server starting...")
    
    import os
    port = int(os.environ.get("PORT", 5000))
    print(app.url_map)
    app.run(host='0.0.0.0', port=port)

