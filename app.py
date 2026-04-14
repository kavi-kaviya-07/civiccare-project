import pymysql
pymysql.install_as_MySQLdb()
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import MySQLdb
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'civiccare-secret-key-change-in-production'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ── MySQL Configuration (change these) ──
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root'
app.config['MYSQL_DB'] = 'civic_system'

def get_db():
    return MySQLdb.connect(
        host=app.config['MYSQL_HOST'],
        user=app.config['MYSQL_USER'],
        passwd=app.config['MYSQL_PASSWORD'],
        db=app.config['MYSQL_DB'],
        cursorclass=MySQLdb.cursors.DictCursor
    )

# ───────── Auth ─────────
def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def role_required(role):
    def decorator(f):
        from functools import wraps
        @wraps(f)
        def decorated(*args, **kwargs):
            if session.get('role') != role:
                flash('Access denied.', 'error')
                return redirect(url_for('login'))
            return f(*args, **kwargs)
        return decorated
    return decorator

@app.route('/')
def index():
    if 'user_id' in session:
        role = session['role']
        if role == 'citizen': return redirect(url_for('citizen_dashboard'))
        elif role == 'admin': return redirect(url_for('admin_dashboard'))
        elif role == 'fieldworker': return redirect(url_for('fieldworker_dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']   # ✅ NEW LINE

        db = get_db()
        cur = db.cursor()
        cur.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cur.fetchone()
        cur.close(); db.close()

        # ✅ UPDATED CONDITION
        if user and user['password'] == password and user['role'] == role:
            session['user_id'] = user['id']
            session['user_name'] = user.get('name', 'User')
            session['role'] = user['role']
            session['email'] = user['email']

            flash(f'Welcome back!', 'success')

            if role == 'citizen':
                return redirect(url_for('citizen_dashboard'))
            elif role == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('fieldworker_dashboard'))

        flash('Invalid email, password, or role ❌', 'error')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ───────── CITIZEN ROUTES ─────────
@app.route('/citizen')
@login_required
@role_required('citizen')
def citizen_dashboard():
    db = get_db(); cur = db.cursor()
    cur.execute("SELECT * FROM complaints ORDER BY created_at DESC LIMIT 5")
    recent = cur.fetchall()
    cur.execute("SELECT COUNT(*) as c FROM complaints"); total = cur.fetchone()['c']
    cur.execute("SELECT COUNT(*) as c FROM complaints WHERE status='in-progress'"); inp = cur.fetchone()['c']
    cur.execute("SELECT COUNT(*) as c FROM complaints WHERE status='resolved'"); res = cur.fetchone()['c']
    cur.execute("SELECT COUNT(*) as c FROM complaints WHERE priority='critical'"); crit = cur.fetchone()['c']
    cur.close(); db.close()
    return render_template('citizen/dashboard.html', complaints=recent,
                           stats={'total':total,'in_progress':inp,'resolved':res,'critical':crit})

@app.route('/citizen/submit', methods=['GET','POST'])
@login_required
@role_required('citizen')
def citizen_submit():
    if request.method == 'POST':
        db = get_db(); cur = db.cursor()
        cur.execute("SELECT COUNT(*) as c FROM complaints"); count = cur.fetchone()['c']
        cid = f'CMP-{count+1:03d}'
        image_url = None
        if 'image' in request.files and request.files['image'].filename:
            f = request.files['image']
            fname = secure_filename(f.filename)
            fpath = os.path.join(app.config['UPLOAD_FOLDER'], fname)
            f.save(fpath)
            image_url = '/' + fpath
        cur.execute("""INSERT INTO complaints (id,title,description,department,status,priority,
            citizen_id,citizen_name,citizen_email,citizen_phone,image_url,lat,lng,address)
            VALUES (%s,%s,%s,%s,'submitted',%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
            (cid, request.form['title'], request.form['description'], request.form['department'],
             request.form.get('priority','medium'), session['user_id'], session['user_name'],
             session['email'], request.form.get('phone',''), image_url,
             request.form.get('lat'), request.form.get('lng'), request.form.get('address','')))
        db.commit(); cur.close(); db.close()
        flash(f'Complaint {cid} submitted successfully!', 'success')
        return redirect(url_for('citizen_complaints'))
    return render_template('citizen/submit.html')

@app.route('/citizen/complaints')
@login_required
@role_required('citizen')
def citizen_complaints():
    status_filter = request.args.get('status','all')
    db = get_db(); cur = db.cursor()
    if status_filter == 'all':
        cur.execute("SELECT * FROM complaints WHERE citizen_id=%s ORDER BY created_at DESC", (session['user_id'],))
    else:
        cur.execute("SELECT * FROM complaints WHERE citizen_id=%s AND status=%s ORDER BY created_at DESC",
                    (session['user_id'], status_filter))
    complaints = cur.fetchall()
    cur.close(); db.close()
    return render_template('citizen/my_complaints.html', complaints=complaints, current_filter=status_filter)

@app.route('/citizen/feed')
@login_required
@role_required('citizen')
def citizen_feed():
    db = get_db(); cur = db.cursor()
    cur.execute("SELECT * FROM complaints ORDER BY created_at DESC")
    complaints = cur.fetchall()
    cur.close(); db.close()
    return render_template('citizen/feed.html', complaints=complaints)

@app.route('/citizen/notifications')
@login_required
@role_required('citizen')
def citizen_notifications():
    db = get_db(); cur = db.cursor()
    cur.execute("SELECT * FROM notifications WHERE user_id=%s ORDER BY created_at DESC", (session['user_id'],))
    notifs = cur.fetchall()
    cur.close(); db.close()
    return render_template('citizen/notifications.html', notifications=notifs)

@app.route('/citizen/feedback', methods=['POST'])
@login_required
@role_required('citizen')
def citizen_feedback():
    db = get_db(); cur = db.cursor()
    cur.execute("UPDATE complaints SET feedback_rating=%s, feedback_comment=%s WHERE id=%s",
                (request.form['rating'], request.form['comment'], request.form['complaint_id']))
    db.commit(); cur.close(); db.close()
    flash('Thank you for your feedback!', 'success')
    return redirect(url_for('citizen_complaints'))

# ───────── ADMIN ROUTES ─────────
@app.route('/admin')
@login_required
@role_required('admin')
def admin_dashboard():
    db = get_db(); cur = db.cursor()
    cur.execute("SELECT COUNT(*) as c FROM complaints"); total = cur.fetchone()['c']
    cur.execute("SELECT COUNT(*) as c FROM complaints WHERE status!='resolved'"); pend = cur.fetchone()['c']
    cur.execute("SELECT COUNT(*) as c FROM complaints WHERE status='resolved'"); res = cur.fetchone()['c']
    cur.execute("SELECT COUNT(*) as c FROM complaints WHERE priority='critical'"); crit = cur.fetchone()['c']
    cur.execute("SELECT status, COUNT(*) as c FROM complaints GROUP BY status"); status_data = cur.fetchall()
    cur.execute("SELECT * FROM department_stats"); dept_stats = cur.fetchall()
    cur.close(); db.close()
    return render_template('admin/dashboard.html',
                           stats={'total':total,'pending':pend,'resolved':res,'critical':crit},
                           status_data=status_data, dept_stats=dept_stats)

@app.route('/admin/complaints')
@login_required
@role_required('admin')
def admin_complaints():
    db = get_db(); cur = db.cursor()
    q = "SELECT c.*, u.name as worker_name FROM complaints c LEFT JOIN users u ON c.assigned_to=u.id WHERE 1=1"
    params = []
    if request.args.get('status') and request.args['status'] != 'all':
        q += " AND c.status=%s"; params.append(request.args['status'])
    if request.args.get('department') and request.args['department'] != 'all':
        q += " AND c.department=%s"; params.append(request.args['department'])
    if request.args.get('priority') and request.args['priority'] != 'all':
        q += " AND c.priority=%s"; params.append(request.args['priority'])
    if request.args.get('search'):
        q += " AND (c.title LIKE %s OR c.id LIKE %s)"
        s = f"%{request.args['search']}%"; params.extend([s,s])
    q += " ORDER BY c.created_at DESC"
    cur.execute(q, params)
    complaints = cur.fetchall()
    cur.execute("SELECT * FROM users WHERE role='fieldworker'")
    workers = cur.fetchall()
    cur.close(); db.close()
    return render_template('admin/complaints.html', complaints=complaints, workers=workers,
                           filters=request.args)

@app.route('/admin/update_complaint', methods=['POST'])
@login_required
@role_required('admin')
def admin_update_complaint():
    db = get_db(); cur = db.cursor()
    cid = request.form['complaint_id']
    if 'status' in request.form:
        cur.execute("UPDATE complaints SET status=%s WHERE id=%s", (request.form['status'], cid))
    if 'assigned_to' in request.form and request.form['assigned_to']:
        cur.execute("UPDATE complaints SET assigned_to=%s WHERE id=%s", (request.form['assigned_to'], cid))
    if 'estimated_resolution' in request.form and request.form['estimated_resolution']:
        cur.execute("UPDATE complaints SET estimated_resolution=%s WHERE id=%s",
                    (request.form['estimated_resolution'], cid))
    db.commit(); cur.close(); db.close()
    flash('Complaint updated successfully!', 'success')
    return redirect(url_for('admin_complaints'))

@app.route('/admin/escalations')
@login_required
@role_required('admin')
def admin_escalations():
    db = get_db(); cur = db.cursor()
    cur.execute("SELECT * FROM complaints WHERE priority='critical' AND status!='resolved' ORDER BY created_at ASC")
    escalated = cur.fetchall()
    cur.close(); db.close()
    return render_template('admin/escalations.html', complaints=escalated)

@app.route('/admin/analytics')
@login_required
@role_required('admin')
def admin_analytics():
    db = get_db(); cur = db.cursor()
    cur.execute("SELECT * FROM department_stats"); dept_stats = cur.fetchall()
    cur.execute("SELECT department, COUNT(*) as c FROM complaints GROUP BY department"); area_data = cur.fetchall()
    cur.execute("SELECT status, COUNT(*) as c FROM complaints GROUP BY status"); status_data = cur.fetchall()
    cur.close(); db.close()
    return render_template('admin/analytics.html', dept_stats=dept_stats, area_data=area_data, status_data=status_data)

@app.route('/admin/heatmap')
@login_required
@role_required('admin')
def admin_heatmap():
    db = get_db(); cur = db.cursor()
    cur.execute("SELECT address, COUNT(*) as c FROM complaints GROUP BY address ORDER BY c DESC")
    area_stats = cur.fetchall()
    cur.execute("SELECT * FROM complaints WHERE lat IS NOT NULL")
    complaints = cur.fetchall()
    cur.close(); db.close()
    return render_template('admin/heatmap.html', area_stats=area_stats, complaints=complaints)

# ───────── FIELD WORKER ROUTES ─────────
@app.route('/fieldworker')
@login_required
@role_required('fieldworker')
def fieldworker_dashboard():
    db = get_db(); cur = db.cursor()
    uid = session['user_id']
    cur.execute("SELECT * FROM complaints WHERE assigned_to=%s ORDER BY created_at DESC", (uid,))
    assigned = cur.fetchall()
    total = len(assigned)
    pending = len([c for c in assigned if c['status'] != 'resolved'])
    resolved = len([c for c in assigned if c['status'] == 'resolved'])
    critical = len([c for c in assigned if c['priority'] == 'critical'])
    cur.close(); db.close()
    return render_template('fieldworker/dashboard.html', complaints=assigned,
                           stats={'total':total,'pending':pending,'resolved':resolved,'critical':critical})

@app.route('/fieldworker/tasks')
@login_required
@role_required('fieldworker')
def fieldworker_tasks():
    status_filter = request.args.get('status','all')
    db = get_db(); cur = db.cursor()
    if status_filter == 'all':
        cur.execute("SELECT * FROM complaints WHERE assigned_to=%s ORDER BY created_at DESC", (session['user_id'],))
    else:
        cur.execute("SELECT * FROM complaints WHERE assigned_to=%s AND status=%s ORDER BY created_at DESC",
                    (session['user_id'], status_filter))
    tasks = cur.fetchall()
    cur.close(); db.close()
    return render_template('fieldworker/tasks.html', tasks=tasks, current_filter=status_filter)

@app.route('/fieldworker/complaint/<cid>')
@login_required
@role_required('fieldworker')
def fieldworker_complaint_detail(cid):
    db = get_db(); cur = db.cursor()
    cur.execute("SELECT * FROM complaints WHERE id=%s AND assigned_to=%s", (cid, session['user_id']))
    complaint = cur.fetchone()
    cur.close(); db.close()
    if not complaint:
        flash('Complaint not found.', 'error')
        return redirect(url_for('fieldworker_dashboard'))
    return render_template('fieldworker/complaint_detail.html', complaint=complaint)

@app.route('/fieldworker/resolve', methods=['POST'])
@login_required
@role_required('fieldworker')
def fieldworker_resolve():
    db = get_db(); cur = db.cursor()
    cid = request.form['complaint_id']
    resolution_image = None
    if 'resolution_image' in request.files and request.files['resolution_image'].filename:
        f = request.files['resolution_image']
        fname = secure_filename(f.filename)
        fpath = os.path.join(app.config['UPLOAD_FOLDER'], fname)
        f.save(fpath)
        resolution_image = '/' + fpath
    cur.execute("UPDATE complaints SET status='resolved', resolution_image_url=%s, resolution_notes=%s WHERE id=%s",
                (resolution_image, request.form.get('notes',''), cid))
    # Create notification for citizen
    cur.execute("SELECT citizen_id FROM complaints WHERE id=%s", (cid,))
    comp = cur.fetchone()
    if comp:
        cur.execute("INSERT INTO notifications (user_id,title,description) VALUES (%s,%s,%s)",
                    (comp['citizen_id'], f'Complaint {cid} resolved',
                     'Your complaint has been resolved. Please provide feedback.'))
    db.commit(); cur.close(); db.close()
    flash(f'Complaint {cid} marked as resolved!', 'success')
    return redirect(url_for('fieldworker_dashboard'))

@app.route('/fieldworker/map')
@login_required
@role_required('fieldworker')
def fieldworker_map():
    db = get_db(); cur = db.cursor()
    cur.execute("SELECT * FROM complaints WHERE assigned_to=%s AND lat IS NOT NULL", (session['user_id'],))
    complaints = cur.fetchall()
    cur.close(); db.close()
    return render_template('fieldworker/map.html', complaints=complaints)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
