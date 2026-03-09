import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL
from flask_bcrypt import Bcrypt
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.urandom(24)

# MySQL Configuration
app.config['MYSQL_HOST'] = os.getenv('MYSQL_HOST', 'localhost')
app.config['MYSQL_USER'] = os.getenv('MYSQL_USER', 'root')
app.config['MYSQL_PASSWORD'] = os.getenv('MYSQL_PASSWORD', 'soorya@2006')
app.config['MYSQL_DB'] = os.getenv('MYSQL_DB', 'sports_hub_db')
app.config['MYSQL_CURSORCLASS'] = 'DictCursor'

mysql = MySQL(app)
bcrypt = Bcrypt(app)

# --- Initialization Logic ---
def setup_initial_data():
    """Calculates and sets up initial data (Admin, Facilities) if not present."""
    with app.app_context():
        # 1. Setup Admin
        username = 'admin'
        password = 'admin123'
        email = 'admin@sportshub.com'
        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')
        
        try:
            cur = mysql.connection.cursor()
            cur.execute("SELECT * FROM users WHERE username = %s", [username])
            if not cur.fetchone():
                print("Creating admin user...")
                cur.execute("INSERT INTO users(username, email, password, role) VALUES(%s, %s, %s, 'admin')", 
                            (username, email, hashed_pw))
                mysql.connection.commit()
            
            # 2. Setup Facilities
            # Check if facilities exist
            cur.execute("SELECT COUNT(*) FROM facilities")
            count = cur.fetchone()['COUNT(*)'] if cur.rowcount > 0 else 0 
            # Note: fetchone returns a dictionary with DictCursor, or tuple with default. 
            # app.py uses default cursor (tuple) usually unless configured otherwise.
            # Let's check cursor config. Flask-MySQLdb usually returns tuples by default.
            # But the code earlier used data['password'] implying dict cursor?
            # Let me check login route usage: data['password']. YES, it uses DictCursor?
            # Wait, app.py earlier:
            # result = cur.execute(...) -> if result > 0: data = cur.fetchone(); password = data['password']
            # If default cursor, data would be tuple. If accessing by string, it's DictCursor.
            # However, Flask-MySQLdb default is tuple. 
            # I will ensure safe handling or assuming it works as previous code did.
            # Actually, looking at previous code `data['password']`, it seems like it might be returning a dict
            # OR the previous code I saw was:
            # cur = mysql.connection.cursor() ... data = cur.fetchone() ... password = data['password']
            # If that worked, it's a DictCursor. 
            # I will stick to tuple index for safety in count check: result[0].
            
            # Update: Checking previous `app.py` view, the login function used `data['password']`.
            # This implies the cursor factory is set to DictCursor globally or passed.
            # But I don't see it set in the visible `app.py` snippet (lines 1-118).
            # I'll check `app.py` full content later if needed, but for now I'll use a safe check.
            
            # Actually, to be safe and consistent with "update_facilities.py":
            # That script just truncated and inserted.
            # I'll add a flag or check if specific count < 10.
            
            facilities_data = [
                ("Cricket Coaching", "Cricket", "Professional cricket coaching with net practice", 600, "images/cricket.png"),
                ("Football Training", "Football", "Standard football field training sessions", 500, "images/football.png"),
                ("Basketball Coaching", "Basketball", "Indoor court coaching on wooden flooring", 450, "images/basketball.png"),
                ("Volleyball Training", "Volleyball", "Indoor volleyball training with professional coaches", 400, "images/volleyball.png"),
                ("Badminton Coaching", "Badminton", "Synthetic court badminton coaching", 350, "images/badminton.png"),
                ("Tennis Coaching", "Tennis", "Professional tennis coaching on synthetic courts", 550, "images/tennis.png"),
                ("Swimming Training", "Swimming", "Olympic pool swimming lessons and training", 700, "images/pool.png"),
                ("Gym / Fitness Training", "Gym", "Full body workout and fitness training", 300, "images/gym.png"),
                ("Athletics Training", "Athletics", "Track and field athletics coaching", 450, "images/athletics.png"),
                ("Yoga & Fitness Sessions", "Yoga", "Morning yoga and meditation sessions", 250, "images/yoga.png")
            ]
            
            # We will only insert if table is empty to avoid duplicates on every reload.
            # Or we can upsert. For simplicity, check emptiness.
            cur.execute("SELECT COUNT(*) FROM facilities")
            result = cur.fetchone() 
            # result is tuple (count,) or dict {'COUNT(*)': count}
            count = result[0] if isinstance(result, tuple) else result['COUNT(*)']
            
            if count == 0:
                print("Populating facilities...")
                for name, type_, desc, rate, img in facilities_data:
                    cur.execute(
                        "INSERT INTO facilities (name, type, description, hourly_rate, image_url) VALUES (%s, %s, %s, %s, %s)",
                        (name, type_, desc, rate, img)
                    )
                mysql.connection.commit()
                print("Facilities populated.")
                
            cur.close()
        except Exception as e:
            print(f"Error in setup_initial_data: {e}")

# Call setup on startup (in main block)


@app.route('/')
@app.route('/')
def index():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM facilities")
    facilities = cur.fetchall()
    cur.close()
    return render_template('index.html', facilities=facilities)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')
        
        try:
            cur = mysql.connection.cursor()
            cur.execute("INSERT INTO users(username, email, password) VALUES(%s, %s, %s)", (username, email, hashed_pw))
            mysql.connection.commit()
            cur.close()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for('login'))
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
            
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password_candidate = request.form['password']
        
        cur = mysql.connection.cursor()
        result = cur.execute("SELECT * FROM users WHERE username = %s", [username])
        
        if result > 0:
            data = cur.fetchone()
            password = data['password']
            
            if bcrypt.check_password_hash(password, password_candidate):
                session['logged_in'] = True
                session['username'] = username
                session['user_id'] = data['id']
                session['role'] = data['role']
                
                flash("You are now logged in", "success")
                if data['role'] == 'admin':
                    return redirect(url_for('admin_dashboard'))
                return redirect(url_for('dashboard'))
            else:
                flash("Invalid login", "danger")
        else:
            flash("Username not found", "danger")
        cur.close()
            
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'logged_in' in session:
        cur = mysql.connection.cursor()
        # Fetch bookings with facility details and calculate total amount (rate * duration in hours)
        # Using TIMESTAMPDIFF to get hours. 
        query = """
            SELECT b.*, f.name as facility_name, f.hourly_rate,
            (TIMESTAMPDIFF(HOUR, b.start_time, b.end_time) * f.hourly_rate) as total_amount
            FROM bookings b 
            JOIN facilities f ON b.facility_id = f.id 
            WHERE b.user_id = %s
            ORDER BY b.booking_date DESC, b.start_time ASC
        """
        cur.execute(query, [session['user_id']])
        bookings = cur.fetchall()
        cur.close()
        return render_template('dashboard.html', bookings=bookings)
    return redirect(url_for('login'))

@app.route('/logout')
def logout():
    session.clear()
    flash("You are logged out", "success")
    return redirect(url_for('login'))

@app.route('/book/<int:facility_id>', methods=['GET', 'POST'])
def book_facility(facility_id):
    if 'logged_in' not in session:
        flash("Please login to book", "warning")
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        date = request.form['date']
        start_time = request.form['start_time']
        duration = int(request.form['duration'])
        
        # Calculate End Time
        # Parse start_time string to hours/minutes
        from datetime import datetime, timedelta
        
        # Create a dummy date to perform time calculation
        dummy_date = datetime.strptime(f"2000-01-01 {start_time}", "%Y-%m-%d %H:%M")
        end_date_time = dummy_date + timedelta(hours=duration)
        end_time = end_date_time.strftime("%H:%M")

        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO bookings(user_id, facility_id, booking_date, start_time, end_time) VALUES(%s, %s, %s, %s, %s)",
                    (session['user_id'], facility_id, date, start_time, end_time))
        mysql.connection.commit()
        cur.close()
        flash("Booking requested!", "success")
        return redirect(url_for('dashboard'))
        
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM facilities WHERE id = %s", [facility_id])
    facility = cur.fetchone()
    cur.close()
    return render_template('booking.html', facility=facility)

@app.route('/admin_dashboard')
def admin_dashboard():
    if 'logged_in' in session and session.get('role') == 'admin':
        cur = mysql.connection.cursor()
        # Fetch pending bookings with details
        query = """
            SELECT b.*, u.username, f.name as facility_name 
            FROM bookings b 
            JOIN users u ON b.user_id = u.id 
            JOIN facilities f ON b.facility_id = f.id 
            WHERE b.status = 'pending'
            ORDER BY b.booking_date ASC
        """
        cur.execute(query)
        bookings = cur.fetchall()
        cur.close()
        return render_template('admin_dashboard.html', bookings=bookings)
        
    flash("Access denied. Admin only.", "danger")
    return redirect(url_for('dashboard'))

@app.route('/approve_booking/<int:booking_id>', methods=['POST'])
def approve_booking(booking_id):
    if 'logged_in' in session and session.get('role') == 'admin':
        cur = mysql.connection.cursor()
        cur.execute("UPDATE bookings SET status = 'confirmed' WHERE id = %s", [booking_id])
        mysql.connection.commit()
        cur.close()
        flash("Booking approved successfully!", "success")
        return redirect(url_for('admin_dashboard'))
    return redirect(url_for('login'))

@app.route('/reject_booking/<int:booking_id>', methods=['POST'])
def reject_booking(booking_id):
    if 'logged_in' in session and session.get('role') == 'admin':
        cur = mysql.connection.cursor()
        cur.execute("UPDATE bookings SET status = 'cancelled' WHERE id = %s", [booking_id])
        mysql.connection.commit()
        cur.close()
        flash("Booking rejected.", "info")
        return redirect(url_for('admin_dashboard'))
    return redirect(url_for('login'))

if __name__ == '__main__':
    setup_initial_data()
    app.run(debug=True)
