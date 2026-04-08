from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import (Movie, Theater, Screen, Seat, Showtime, Booking,
                        Payment, Concession, Customer)
from datetime import datetime, date, time
from functools import wraps

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if not current_user.is_admin:
            flash('Admin access required.', 'danger')
            return redirect(url_for('movies.index'))
        return f(*args, **kwargs)
    return decorated


@admin_bp.route('/')
@admin_required
def dashboard():
    stats = {
        'movies': Movie.query.count(),
        'theaters': Theater.query.count(),
        'screens': Screen.query.count(),
        'customers': Customer.query.count(),
        'bookings': Booking.query.count(),
        'revenue': db.session.query(db.func.sum(Payment.amount))
                    .filter(Payment.status == 'Success').scalar() or 0,
    }
    recent_bookings = (Booking.query
                       .order_by(Booking.booking_date.desc())
                       .limit(10).all())
    return render_template('admin/dashboard.html', stats=stats,
                           recent_bookings=recent_bookings)


@admin_bp.route('/movies')
@admin_required
def manage_movies():
    movies = Movie.query.order_by(Movie.title).all()
    return render_template('admin/movies.html', movies=movies)


@admin_bp.route('/movies/add', methods=['GET', 'POST'])
@admin_required
def add_movie():
    if request.method == 'POST':
        movie = Movie(
            title=request.form['title'],
            genre=request.form['genre'],
            duration=int(request.form['duration']),
            rating=float(request.form.get('rating', 0)),
            release_date=datetime.strptime(request.form['release_date'], '%Y-%m-%d').date(),
            language=request.form['language'],
            description=request.form.get('description', '')
        )
        db.session.add(movie)
        db.session.commit()
        flash('Movie added.', 'success')
        return redirect(url_for('admin.manage_movies'))
    return render_template('admin/add_movie.html')


@admin_bp.route('/movies/edit/<int:movie_id>', methods=['GET', 'POST'])
@admin_required
def edit_movie(movie_id):
    movie = Movie.query.get_or_404(movie_id)
    if request.method == 'POST':
        movie.title = request.form['title']
        movie.genre = request.form['genre']
        movie.duration = int(request.form['duration'])
        movie.rating = float(request.form.get('rating', 0))
        movie.release_date = datetime.strptime(request.form['release_date'], '%Y-%m-%d').date()
        movie.language = request.form['language']
        movie.description = request.form.get('description', '')
        db.session.commit()
        flash('Movie updated.', 'success')
        return redirect(url_for('admin.manage_movies'))
    return render_template('admin/edit_movie.html', movie=movie)


@admin_bp.route('/movies/delete/<int:movie_id>', methods=['POST'])
@admin_required
def delete_movie(movie_id):
    movie = Movie.query.get_or_404(movie_id)
    db.session.delete(movie)
    db.session.commit()
    flash('Movie deleted.', 'success')
    return redirect(url_for('admin.manage_movies'))


@admin_bp.route('/theaters')
@admin_required
def manage_theaters():
    theaters = Theater.query.order_by(Theater.name).all()
    return render_template('admin/theaters.html', theaters=theaters)


@admin_bp.route('/theaters/add', methods=['GET', 'POST'])
@admin_required
def add_theater():
    if request.method == 'POST':
        theater = Theater(
            name=request.form['name'],
            location=request.form['location'],
            contact_info=request.form.get('contact_info', '')
        )
        db.session.add(theater)
        db.session.commit()
        flash('Theater added.', 'success')
        return redirect(url_for('admin.manage_theaters'))
    return render_template('admin/add_theater.html')


@admin_bp.route('/theaters/delete/<int:theater_id>', methods=['POST'])
@admin_required
def delete_theater(theater_id):
    theater = Theater.query.get_or_404(theater_id)
    db.session.delete(theater)
    db.session.commit()
    flash('Theater deleted.', 'success')
    return redirect(url_for('admin.manage_theaters'))


@admin_bp.route('/screens/add', methods=['GET', 'POST'])
@admin_required
def add_screen():
    theaters = Theater.query.order_by(Theater.name).all()
    if request.method == 'POST':
        theater_id = int(request.form['theater_id'])
        screen_name = request.form['screen_name']
        capacity = int(request.form['capacity'])
        screen_type = request.form['screen_type']
        rows = request.form.get('rows', '').strip().upper()
        seats_per_row = int(request.form.get('seats_per_row', 10))

        screen = Screen(
            theater_id=theater_id,
            screen_name=screen_name,
            capacity=capacity,
            screen_type=screen_type
        )
        db.session.add(screen)
        db.session.flush()

        # Auto-generate seats
        if rows:
            for row_letter in rows.split(','):
                row_letter = row_letter.strip()
                if row_letter:
                    for num in range(1, seats_per_row + 1):
                        seat = Seat(
                            screen_id=screen.screen_id,
                            seat_row=row_letter,
                            seat_number=num,
                            seat_type='Regular'
                        )
                        db.session.add(seat)

        db.session.commit()
        flash(f'Screen "{screen_name}" added successfully.', 'success')
        return redirect(url_for('admin.manage_theaters'))
    return render_template('admin/add_screen.html', theaters=theaters)


@admin_bp.route('/showtimes')
@admin_required
def manage_showtimes():
    showtimes = (Showtime.query
                 .order_by(Showtime.show_date.desc(), Showtime.start_time)
                 .all())
    return render_template('admin/showtimes.html', showtimes=showtimes)


@admin_bp.route('/showtimes/add', methods=['GET', 'POST'])
@admin_required
def add_showtime():
    if request.method == 'POST':
        showtime = Showtime(
            movie_id=int(request.form['movie_id']),
            screen_id=int(request.form['screen_id']),
            show_date=datetime.strptime(request.form['show_date'], '%Y-%m-%d').date(),
            start_time=datetime.strptime(request.form['start_time'], '%H:%M').time(),
            end_time=datetime.strptime(request.form['end_time'], '%H:%M').time(),
            price=float(request.form['price'])
        )
        db.session.add(showtime)
        db.session.commit()
        flash('Showtime added.', 'success')
        return redirect(url_for('admin.manage_showtimes'))
    movies = Movie.query.order_by(Movie.title).all()
    screens = Screen.query.all()
    return render_template('admin/add_showtime.html', movies=movies, screens=screens)


@admin_bp.route('/showtimes/delete/<int:showtime_id>', methods=['POST'])
@admin_required
def delete_showtime(showtime_id):
    showtime = Showtime.query.get_or_404(showtime_id)
    db.session.delete(showtime)
    db.session.commit()
    flash('Showtime deleted.', 'success')
    return redirect(url_for('admin.manage_showtimes'))


@admin_bp.route('/concessions')
@admin_required
def manage_concessions():
    concessions = Concession.query.order_by(Concession.category, Concession.name).all()
    return render_template('admin/concessions.html', concessions=concessions)


@admin_bp.route('/concessions/add', methods=['GET', 'POST'])
@admin_required
def add_concession():
    if request.method == 'POST':
        concession = Concession(
            name=request.form['name'],
            category=request.form['category'],
            price=float(request.form['price']),
            availability=bool(request.form.get('availability'))
        )
        db.session.add(concession)
        db.session.commit()
        flash('Concession item added.', 'success')
        return redirect(url_for('admin.manage_concessions'))
    return render_template('admin/add_concession.html')


@admin_bp.route('/concessions/toggle/<int:concession_id>', methods=['POST'])
@admin_required
def toggle_concession(concession_id):
    concession = Concession.query.get_or_404(concession_id)
    concession.availability = not concession.availability
    db.session.commit()
    flash(f'"{concession.name}" marked as {"available" if concession.availability else "unavailable"}.', 'success')
    return redirect(url_for('admin.manage_concessions'))


@admin_bp.route('/concessions/delete/<int:concession_id>', methods=['POST'])
@admin_required
def delete_concession(concession_id):
    concession = Concession.query.get_or_404(concession_id)
    db.session.delete(concession)
    db.session.commit()
    flash('Concession item deleted.', 'success')
    return redirect(url_for('admin.manage_concessions'))
