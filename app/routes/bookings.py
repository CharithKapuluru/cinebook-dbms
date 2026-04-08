from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import (Showtime, Screen, Theater, Movie, Seat, Booking,
                        Ticket, Payment, Concession, ConcessionOrder)
from datetime import datetime

bookings_bp = Blueprint('bookings', __name__)


@bookings_bp.route('/select-seats/<int:showtime_id>')
@login_required
def select_seats(showtime_id):
    showtime = Showtime.query.get_or_404(showtime_id)
    screen = Screen.query.get(showtime.screen_id)
    theater = Theater.query.get(screen.theater_id)
    movie = Movie.query.get(showtime.movie_id)

    seats = (Seat.query
             .filter_by(screen_id=screen.screen_id)
             .order_by(Seat.seat_row, Seat.seat_number)
             .all())

    # Find booked seat IDs for this showtime
    booked_seat_ids = set()
    active_bookings = (Booking.query
                       .filter_by(showtime_id=showtime_id)
                       .filter(Booking.status != 'Cancelled')
                       .all())
    for b in active_bookings:
        for t in b.tickets:
            booked_seat_ids.add(t.seat_id)

    # Group seats by row
    seat_rows = {}
    for seat in seats:
        if seat.seat_row not in seat_rows:
            seat_rows[seat.seat_row] = []
        seat_rows[seat.seat_row].append({
            'seat': seat,
            'booked': seat.seat_id in booked_seat_ids
        })

    return render_template('select_seats.html', showtime=showtime, screen=screen,
                           theater=theater, movie=movie, seat_rows=seat_rows)


@bookings_bp.route('/booking-summary', methods=['POST'])
@login_required
def booking_summary():
    showtime_id = request.form.get('showtime_id', type=int)
    seat_ids = request.form.getlist('seats', type=int)

    if not seat_ids:
        flash('Please select at least one seat.', 'danger')
        return redirect(url_for('bookings.select_seats', showtime_id=showtime_id))

    showtime = Showtime.query.get_or_404(showtime_id)
    movie = Movie.query.get(showtime.movie_id)
    screen = Screen.query.get(showtime.screen_id)
    theater = Theater.query.get(screen.theater_id)
    seats = Seat.query.filter(Seat.seat_id.in_(seat_ids)).all()

    ticket_total = sum(showtime.price for _ in seats)
    concessions = Concession.query.filter_by(availability=True).all()

    return render_template('booking_summary.html', showtime=showtime, movie=movie,
                           screen=screen, theater=theater, seats=seats,
                           ticket_total=ticket_total, concessions=concessions)


@bookings_bp.route('/process-payment', methods=['POST'])
@login_required
def process_payment():
    showtime_id = request.form.get('showtime_id', type=int)
    seat_ids = request.form.getlist('seat_ids', type=int)
    payment_method = request.form.get('payment_method', 'Credit Card')

    showtime = Showtime.query.get_or_404(showtime_id)

    # Double-booking check
    booked_seat_ids = set()
    active_bookings = (Booking.query
                       .filter_by(showtime_id=showtime_id)
                       .filter(Booking.status != 'Cancelled')
                       .all())
    for b in active_bookings:
        for t in b.tickets:
            booked_seat_ids.add(t.seat_id)

    for sid in seat_ids:
        if sid in booked_seat_ids:
            flash('One or more selected seats are no longer available.', 'danger')
            return redirect(url_for('bookings.select_seats', showtime_id=showtime_id))

    # Calculate totals
    ticket_total = showtime.price * len(seat_ids)
    concession_total = 0.0

    # Process concession orders
    concession_items = []
    concessions = Concession.query.filter_by(availability=True).all()
    for c in concessions:
        qty = request.form.get(f'concession_{c.concession_id}', 0, type=int)
        if qty > 0:
            subtotal = qty * c.price
            concession_total += subtotal
            concession_items.append((c.concession_id, qty, subtotal))

    total_amount = ticket_total + concession_total

    # Create booking
    booking = Booking(
        customer_id=current_user.customer_id,
        showtime_id=showtime_id,
        total_amount=total_amount,
        status='Confirmed'
    )
    db.session.add(booking)
    db.session.flush()

    # Create tickets
    for sid in seat_ids:
        ticket = Ticket(booking_id=booking.booking_id, seat_id=sid, price=showtime.price)
        db.session.add(ticket)

    # Create payment
    payment = Payment(
        booking_id=booking.booking_id,
        amount=total_amount,
        payment_method=payment_method,
        status='Success'
    )
    db.session.add(payment)

    # Create concession orders
    for conc_id, qty, subtotal in concession_items:
        order = ConcessionOrder(
            booking_id=booking.booking_id,
            concession_id=conc_id,
            quantity=qty,
            subtotal=subtotal
        )
        db.session.add(order)

    db.session.commit()
    flash('Booking confirmed!', 'success')
    return redirect(url_for('bookings.booking_detail', booking_id=booking.booking_id))


@bookings_bp.route('/booking/<int:booking_id>')
@login_required
def booking_detail(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.customer_id != current_user.customer_id and not current_user.is_admin:
        flash('Access denied.', 'danger')
        return redirect(url_for('movies.index'))

    movie = Movie.query.get(booking.showtime.movie_id)
    screen = Screen.query.get(booking.showtime.screen_id)
    theater = Theater.query.get(screen.theater_id)

    return render_template('booking_detail.html', booking=booking, movie=movie,
                           screen=screen, theater=theater)


@bookings_bp.route('/my-bookings')
@login_required
def my_bookings():
    bookings = (Booking.query
                .filter_by(customer_id=current_user.customer_id)
                .order_by(Booking.booking_date.desc())
                .all())

    booking_data = []
    for b in bookings:
        movie = Movie.query.get(b.showtime.movie_id)
        booking_data.append({'booking': b, 'movie': movie})

    return render_template('my_bookings.html', booking_data=booking_data)


@bookings_bp.route('/cancel-booking/<int:booking_id>', methods=['POST'])
@login_required
def cancel_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.customer_id != current_user.customer_id:
        flash('Access denied.', 'danger')
        return redirect(url_for('movies.index'))
    if booking.status == 'Cancelled':
        flash('Booking already cancelled.', 'warning')
    else:
        booking.status = 'Cancelled'
        if booking.payment:
            booking.payment.status = 'Refunded'
        db.session.commit()
        flash('Booking cancelled and refund initiated.', 'success')
    return redirect(url_for('bookings.my_bookings'))
