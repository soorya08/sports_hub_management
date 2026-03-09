# Zenith Sports Hub Management System

A premium sports management web application built with **Flask**, **MySQL**, and modern **Glassmorphism CSS**.

## Features
- **User Authentication**: Secure login and registration with Bcrypt.
- **Facility Booking**: Real-time booking for pools, courts, and gyms.
- **User Dashboard**: Track and manage your active bookings.
- **Premium Design**: High-end aesthetics with custom generated sports imagery.

## Setup Instructions

### 1. Database Setup
Ensure you have MySQL installed and running. Execute the `schema.sql` file to create the database and tables.
```bash
mysql -u your_username -p < schema.sql
```

### 2. Environment Configuration
Create a `.env` file in the project root with your database credentials:
```env
MYSQL_HOST=localhost
MYSQL_USER=your_username
MYSQL_PASSWORD=your_password
MYSQL_DB=sports_hub_db
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Application
```bash
python app.py
```
Visit `http://127.0.0.1:5000` in your browser.

## Technologies Used
- **Backend**: Python Flask
- **Frontend**: HTML5, CSS3, Vanilla JS
- **Database**: MySQL
- **Assets**: AI-generated cinematic sports hub imagery
