import os
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'super_secret_modern_key'

# Configuration for file uploads
UPLOAD_FOLDER = os.path.join('static', 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Database Setup
DB_NAME = 'complaints.db'

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Table 1: users
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            user_id TEXT UNIQUE NOT NULL,
            email TEXT NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    
    # Table 2: admin
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            admin_id TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    
    # Table 3: complaints
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_name TEXT NOT NULL,
            user_id TEXT NOT NULL,
            email TEXT NOT NULL,
            problem_type TEXT NOT NULL,
            complaint_title TEXT NOT NULL,
            complaint_description TEXT NOT NULL,
            attachment TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TEXT NOT NULL
        )
    ''')
    
    # Create default admin if not exists
    cursor.execute("SELECT * FROM admin WHERE admin_id = 'admin'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO admin (admin_id, password) VALUES ('admin', 'admin123')")
        
    conn.commit()
    conn.close()

# Initialize DB when the app starts
init_db()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ================= ROUTES =================

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        full_name = request.form.get('full_name')
        user_id = request.form.get('user_id')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if password != confirm_password:
            flash("Passwords do not match!", "error")
            return redirect(url_for('register'))
            
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("INSERT INTO users (full_name, user_id, email, password) VALUES (?, ?, ?, ?)",
                           (full_name, user_id, email, password))
            conn.commit()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for('user_login'))
        except sqlite3.IntegrityError:
            flash("User ID already exists. Please choose another.", "error")
            return redirect(url_for('register'))
        finally:
            conn.close()
            
    return render_template('register.html')

@app.route('/user_login', methods=['GET', 'POST'])
def user_login():
    if request.method == 'POST':
        user_id = request.form.get('user_id')
        password = request.form.get('password')
        
        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE user_id = ? AND password = ?", (user_id, password)).fetchone()
        conn.close()
        
        if user:
            session['user_id'] = user['user_id']
            session['user_name'] = user['full_name']
            session['email'] = user['email']
            return redirect(url_for('user_dashboard'))
        else:
            flash("Invalid User ID or Password.", "error")
            return redirect(url_for('user_login'))
            
    return render_template('user_login.html')

@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        admin_id = request.form.get('admin_id')
        password = request.form.get('password')
        
        conn = get_db_connection()
        admin = conn.execute("SELECT * FROM admin WHERE admin_id = ? AND password = ?", (admin_id, password)).fetchone()
        conn.close()
        
        if admin:
            session['admin_id'] = admin['admin_id']
            return redirect(url_for('admin_dashboard'))
        else:
            flash("Invalid Admin Credentials.", "error")
            return redirect(url_for('admin_login'))
            
    return render_template('admin_login.html')

@app.route('/user_dashboard')
def user_dashboard():
    if 'user_id' not in session:
        flash("Please login to access the dashboard.", "error")
        return redirect(url_for('user_login'))
        
    return render_template('user_dashboard.html', user_name=session.get('user_name'), user_id=session.get('user_id'))

@app.route('/submit_complaint', methods=['POST'])
def submit_complaint():
    if 'user_id' not in session:
        return redirect(url_for('user_login'))
        
    user_name = session.get('user_name')
    user_id = session.get('user_id')
    email = session.get('email')
    problem_type = request.form.get('problem_type')
    complaint_title = request.form.get('complaint_title')
    complaint_description = request.form.get('complaint_description')
    
    # Handle File Upload
    file = request.files.get('attachment')
    filename = ""
    if file and allowed_file(file.filename):
        # Create a unique filename to prevent overwriting
        filename = secure_filename(f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}")
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    conn = get_db_connection()
    conn.execute('''
        INSERT INTO complaints (user_name, user_id, email, problem_type, complaint_title, complaint_description, attachment, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (user_name, user_id, email, problem_type, complaint_title, complaint_description, filename, created_at))
    conn.commit()
    conn.close()
    
    flash("Complaint submitted successfully!", "success")
    return redirect(url_for('user_dashboard'))

@app.route('/admin_dashboard')
def admin_dashboard():
    if 'admin_id' not in session:
        flash("Admin access required.", "error")
        return redirect(url_for('admin_login'))
        
    conn = get_db_connection()
    complaints = conn.execute("SELECT * FROM complaints ORDER BY id DESC").fetchall()
    conn.close()
    
    return render_template('admin_dashboard.html', complaints=complaints)

@app.route('/update_status/<int:id>', methods=['POST'])
def update_status(id):
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))
        
    new_status = request.form.get('status')
    
    conn = get_db_connection()
    conn.execute("UPDATE complaints SET status = ? WHERE id = ?", (new_status, id))
    conn.commit()
    conn.close()
    
    flash("Complaint status updated.", "success")
    return redirect(url_for('admin_dashboard'))

@app.route('/delete/<int:id>', methods=['POST'])
def delete_complaint(id):
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))
        
    conn = get_db_connection()
    conn.execute("DELETE FROM complaints WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    
    flash("Complaint deleted successfully.", "success")
    return redirect(url_for('admin_dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)
