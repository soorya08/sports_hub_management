import os
from flask import Flask, render_template, session

app = Flask(__name__)
app.secret_key = 'preview'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/dashboard')
def dashboard():
    bookings = [
        {'id': 1, 'facility_name': 'Olympic Pool', 'booking_date': '2026-02-15', 'start_time': '10:00', 'end_time': '11:00', 'status': 'confirmed'},
        {'id': 2, 'facility_name': 'Grand Slam Court', 'booking_date': '2026-02-20', 'start_time': '14:00', 'end_time': '16:00', 'status': 'pending'}
    ]
    session['username'] = 'PreviewUser'
    return render_template('dashboard.html', bookings=bookings)

@app.route('/book/1')
def book_facility():
    facility = {'id': 1, 'name': 'Olympic Pool', 'description': 'Temperature controlled pool', 'hourly_rate': 15.00}
    return render_template('booking.html', facility=facility)

if __name__ == '__main__':
    app.run(port=5001, debug=True)
