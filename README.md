# CineBook — Movie Theater Booking System

A full-stack web application for browsing movies, selecting seats, and booking tickets online. Built as a Database Management Systems course project at UNT.

**Group 8** | Rithika reddy Patthi · Vaishnavi Kalakonda · Kruthan Reddy Ganji · Charith Kapuluru

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Database | SQLite 3 (via SQLAlchemy ORM) |
| Backend | Python 3 / Flask 3.1 |
| Frontend | HTML5 / Bootstrap 5.3 / JavaScript |
| Auth | Flask-Login + bcrypt |

---

## Features

- Browse and search movies by genre, language, and title
- View showtimes across multiple theaters and screens
- Interactive seat map with real-time availability
- Full booking flow: seat selection → concessions → payment → confirmation
- Booking history and cancellation with refund
- Admin panel: manage movies, theaters, screens, showtimes, and concessions

---

## Setup

```bash
# Clone the repo
git clone https://github.com/CharithKapuluru/cinebook-dbms.git
cd cinebook-dbms

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Seed the database
python seed_data.py

# Run the app
python run.py
```

App runs at **http://localhost:5001**

---

## Login Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@cinebook.com | admin123 |
| Customer | alice@example.com | password |
| Customer | bob@example.com | password |

---

## Database Schema

11 tables normalized to BCNF:

`Movie` · `Theater` · `Screen` · `Seat` · `Showtime` · `Customer` · `Booking` · `Ticket` · `Payment` · `Concession` · `ConcessionOrder`
