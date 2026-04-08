from app import db
from flask_login import UserMixin
from datetime import datetime, date


class Movie(db.Model):
    __tablename__ = 'movie'
    movie_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(200), nullable=False)
    genre = db.Column(db.String(50), nullable=False)
    duration = db.Column(db.Integer, nullable=False)
    rating = db.Column(db.Float)
    release_date = db.Column(db.Date, nullable=False)
    language = db.Column(db.String(30), nullable=False)
    description = db.Column(db.Text)

    showtimes = db.relationship('Showtime', backref='movie', lazy=True)


class Theater(db.Model):
    __tablename__ = 'theater'
    theater_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    contact_info = db.Column(db.String(100))

    screens = db.relationship('Screen', backref='theater', lazy=True)


class Screen(db.Model):
    __tablename__ = 'screen'
    screen_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    theater_id = db.Column(db.Integer, db.ForeignKey('theater.theater_id'), nullable=False)
    screen_name = db.Column(db.String(50), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    screen_type = db.Column(db.String(20), nullable=False, default='Standard')

    seats = db.relationship('Seat', backref='screen', lazy=True)
    showtimes = db.relationship('Showtime', backref='screen', lazy=True)


class Seat(db.Model):
    __tablename__ = 'seat'
    seat_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    screen_id = db.Column(db.Integer, db.ForeignKey('screen.screen_id'), nullable=False)
    seat_row = db.Column(db.String(2), nullable=False)
    seat_number = db.Column(db.Integer, nullable=False)
    seat_type = db.Column(db.String(20), nullable=False, default='Regular')

    __table_args__ = (db.UniqueConstraint('screen_id', 'seat_row', 'seat_number'),)


class Showtime(db.Model):
    __tablename__ = 'showtime'
    showtime_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    movie_id = db.Column(db.Integer, db.ForeignKey('movie.movie_id'), nullable=False)
    screen_id = db.Column(db.Integer, db.ForeignKey('screen.screen_id'), nullable=False)
    show_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    price = db.Column(db.Float, nullable=False)

    bookings = db.relationship('Booking', backref='showtime', lazy=True)


class Customer(UserMixin, db.Model):
    __tablename__ = 'customer'
    customer_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)
    phone = db.Column(db.String(15))
    password_hash = db.Column(db.String(255), nullable=False)
    registration_date = db.Column(db.Date, nullable=False, default=date.today)
    is_admin = db.Column(db.Boolean, default=False)

    bookings = db.relationship('Booking', backref='customer', lazy=True)

    def get_id(self):
        return str(self.customer_id)


class Booking(db.Model):
    __tablename__ = 'booking'
    booking_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.customer_id'), nullable=False)
    showtime_id = db.Column(db.Integer, db.ForeignKey('showtime.showtime_id'), nullable=False)
    booking_date = db.Column(db.DateTime, nullable=False, default=datetime.now)
    total_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='Pending')

    tickets = db.relationship('Ticket', backref='booking', lazy=True)
    payment = db.relationship('Payment', backref='booking', uselist=False, lazy=True)
    concession_orders = db.relationship('ConcessionOrder', backref='booking', lazy=True)


class Ticket(db.Model):
    __tablename__ = 'ticket'
    ticket_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('booking.booking_id'), nullable=False)
    seat_id = db.Column(db.Integer, db.ForeignKey('seat.seat_id'), nullable=False)
    price = db.Column(db.Float, nullable=False)

    seat = db.relationship('Seat', lazy=True)


class Payment(db.Model):
    __tablename__ = 'payment'
    payment_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('booking.booking_id'), nullable=False, unique=True)
    amount = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(30), nullable=False)
    payment_date = db.Column(db.DateTime, nullable=False, default=datetime.now)
    status = db.Column(db.String(20), nullable=False, default='Pending')


class Concession(db.Model):
    __tablename__ = 'concession'
    concession_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    price = db.Column(db.Float, nullable=False)
    availability = db.Column(db.Boolean, nullable=False, default=True)


class ConcessionOrder(db.Model):
    __tablename__ = 'concession_order'
    order_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('booking.booking_id'), nullable=False)
    concession_id = db.Column(db.Integer, db.ForeignKey('concession.concession_id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    subtotal = db.Column(db.Float, nullable=False)

    concession = db.relationship('Concession', lazy=True)
