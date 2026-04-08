"""
Seed data script for CineBook database.
Populates all 11 tables with realistic sample data.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app, db
from app.models import (Movie, Theater, Screen, Seat, Showtime, Customer,
                        Booking, Ticket, Payment, Concession, ConcessionOrder)
from datetime import date, time, datetime, timedelta
import bcrypt


def seed():
    app = create_app()
    with app.app_context():
        # Drop and recreate all tables
        db.drop_all()
        db.create_all()

        # ── 1. Movies ──
        movies = [
            Movie(title='The Dark Knight Returns', genre='Action', duration=152,
                  rating=9.0, release_date=date(2025, 12, 15), language='English',
                  description='A gripping action thriller where Gotham\'s protector returns to face a new menace threatening the city.'),
            Movie(title='Inception: Reloaded', genre='Sci-Fi', duration=148,
                  rating=8.8, release_date=date(2025, 11, 20), language='English',
                  description='A mind-bending sequel exploring deeper layers of dream architecture and reality manipulation.'),
            Movie(title='La Vida Hermosa', genre='Drama', duration=135,
                  rating=8.5, release_date=date(2025, 10, 5), language='Spanish',
                  description='A touching drama about a family rediscovering love and purpose across three generations.'),
            Movie(title='Cosmic Voyage', genre='Sci-Fi', duration=165,
                  rating=8.2, release_date=date(2026, 1, 10), language='English',
                  description='An epic space adventure following a crew\'s journey to a newly discovered habitable planet.'),
            Movie(title='The Last Samurai: Legacy', genre='Action', duration=140,
                  rating=7.9, release_date=date(2025, 11, 1), language='English',
                  description='A historical action epic set in feudal Japan, blending honor, conflict, and cultural legacy.'),
            Movie(title='Midnight in Paris 2', genre='Romance', duration=110,
                  rating=7.5, release_date=date(2025, 12, 25), language='French',
                  description='A romantic journey through modern-day Paris where past and present collide under moonlight.'),
            Movie(title='Comedy Central Live', genre='Comedy', duration=95,
                  rating=7.2, release_date=date(2026, 1, 15), language='English',
                  description='A hilarious stand-up comedy special featuring top comedians performing their best routines.'),
            Movie(title='Whispers of the Forest', genre='Horror', duration=118,
                  rating=7.8, release_date=date(2026, 1, 20), language='English',
                  description='A suspenseful horror film set in an ancient forest where shadows carry dark secrets.'),
        ]
        db.session.add_all(movies)
        db.session.flush()

        # ── 2. Theaters ──
        theaters = [
            Theater(name='CinePlex Downtown', location='123 Main St, Downtown',
                    contact_info='(555) 100-2000'),
            Theater(name='StarLight Multiplex', location='456 Oak Ave, Westside',
                    contact_info='(555) 200-3000'),
            Theater(name='Grand Cinema', location='789 Elm Blvd, Eastside',
                    contact_info='(555) 300-4000'),
        ]
        db.session.add_all(theaters)
        db.session.flush()

        # ── 3. Screens ──
        screens = [
            # CinePlex Downtown
            Screen(theater_id=theaters[0].theater_id, screen_name='Screen 1',
                   capacity=100, screen_type='IMAX'),
            Screen(theater_id=theaters[0].theater_id, screen_name='Screen 2',
                   capacity=80, screen_type='Standard'),
            Screen(theater_id=theaters[0].theater_id, screen_name='Screen 3',
                   capacity=60, screen_type='3D'),
            # StarLight Multiplex
            Screen(theater_id=theaters[1].theater_id, screen_name='Screen A',
                   capacity=120, screen_type='IMAX'),
            Screen(theater_id=theaters[1].theater_id, screen_name='Screen B',
                   capacity=90, screen_type='Standard'),
            # Grand Cinema
            Screen(theater_id=theaters[2].theater_id, screen_name='Hall 1',
                   capacity=70, screen_type='Standard'),
            Screen(theater_id=theaters[2].theater_id, screen_name='Hall 2',
                   capacity=50, screen_type='3D'),
        ]
        db.session.add_all(screens)
        db.session.flush()

        # ── 4. Seats ──
        def create_seats(screen, rows_config):
            """rows_config: list of (row_letter, num_seats, seat_type)"""
            seats = []
            for row_letter, num_seats, seat_type in rows_config:
                for n in range(1, num_seats + 1):
                    seats.append(Seat(
                        screen_id=screen.screen_id,
                        seat_row=row_letter,
                        seat_number=n,
                        seat_type=seat_type
                    ))
            return seats

        all_seats = []
        # Screen 1 (IMAX, 100 seats): A-H Regular, I-J Premium
        all_seats += create_seats(screens[0], [
            ('A', 10, 'Regular'), ('B', 10, 'Regular'), ('C', 10, 'Regular'),
            ('D', 10, 'Regular'), ('E', 10, 'Regular'), ('F', 10, 'Regular'),
            ('G', 10, 'Regular'), ('H', 10, 'Regular'),
            ('I', 10, 'Premium'), ('J', 10, 'Premium'),
        ])
        # Screen 2 (Standard, 80 seats)
        all_seats += create_seats(screens[1], [
            ('A', 10, 'Regular'), ('B', 10, 'Regular'), ('C', 10, 'Regular'),
            ('D', 10, 'Regular'), ('E', 10, 'Regular'), ('F', 10, 'Regular'),
            ('G', 10, 'Premium'), ('H', 10, 'VIP'),
        ])
        # Screen 3 (3D, 60 seats)
        all_seats += create_seats(screens[2], [
            ('A', 10, 'Regular'), ('B', 10, 'Regular'), ('C', 10, 'Regular'),
            ('D', 10, 'Regular'), ('E', 10, 'Premium'), ('F', 10, 'VIP'),
        ])
        # Screen A (IMAX, 120 seats)
        all_seats += create_seats(screens[3], [
            ('A', 12, 'Regular'), ('B', 12, 'Regular'), ('C', 12, 'Regular'),
            ('D', 12, 'Regular'), ('E', 12, 'Regular'), ('F', 12, 'Regular'),
            ('G', 12, 'Regular'), ('H', 12, 'Premium'),
            ('I', 12, 'Premium'), ('J', 12, 'VIP'),
        ])
        # Screen B (Standard, 90 seats)
        all_seats += create_seats(screens[4], [
            ('A', 10, 'Regular'), ('B', 10, 'Regular'), ('C', 10, 'Regular'),
            ('D', 10, 'Regular'), ('E', 10, 'Regular'), ('F', 10, 'Regular'),
            ('G', 10, 'Regular'), ('H', 10, 'Premium'), ('I', 10, 'VIP'),
        ])
        # Hall 1 (Standard, 70 seats)
        all_seats += create_seats(screens[5], [
            ('A', 10, 'Regular'), ('B', 10, 'Regular'), ('C', 10, 'Regular'),
            ('D', 10, 'Regular'), ('E', 10, 'Regular'),
            ('F', 10, 'Premium'), ('G', 10, 'VIP'),
        ])
        # Hall 2 (3D, 50 seats)
        all_seats += create_seats(screens[6], [
            ('A', 10, 'Regular'), ('B', 10, 'Regular'), ('C', 10, 'Regular'),
            ('D', 10, 'Premium'), ('E', 10, 'VIP'),
        ])

        db.session.add_all(all_seats)
        db.session.flush()

        # ── 5. Showtimes (upcoming dates) ──
        today = date.today()
        showtimes = [
            # The Dark Knight Returns
            Showtime(movie_id=movies[0].movie_id, screen_id=screens[0].screen_id,
                     show_date=today + timedelta(days=1), start_time=time(10, 0),
                     end_time=time(12, 32), price=15.00),
            Showtime(movie_id=movies[0].movie_id, screen_id=screens[0].screen_id,
                     show_date=today + timedelta(days=1), start_time=time(14, 0),
                     end_time=time(16, 32), price=15.00),
            Showtime(movie_id=movies[0].movie_id, screen_id=screens[3].screen_id,
                     show_date=today + timedelta(days=2), start_time=time(19, 0),
                     end_time=time(21, 32), price=18.00),
            # Inception: Reloaded
            Showtime(movie_id=movies[1].movie_id, screen_id=screens[1].screen_id,
                     show_date=today + timedelta(days=1), start_time=time(11, 0),
                     end_time=time(13, 28), price=12.50),
            Showtime(movie_id=movies[1].movie_id, screen_id=screens[4].screen_id,
                     show_date=today + timedelta(days=3), start_time=time(16, 30),
                     end_time=time(18, 58), price=12.50),
            # La Vida Hermosa
            Showtime(movie_id=movies[2].movie_id, screen_id=screens[5].screen_id,
                     show_date=today + timedelta(days=1), start_time=time(13, 0),
                     end_time=time(15, 15), price=11.00),
            # Cosmic Voyage
            Showtime(movie_id=movies[3].movie_id, screen_id=screens[2].screen_id,
                     show_date=today + timedelta(days=2), start_time=time(18, 0),
                     end_time=time(20, 45), price=14.00),
            Showtime(movie_id=movies[3].movie_id, screen_id=screens[6].screen_id,
                     show_date=today + timedelta(days=3), start_time=time(20, 0),
                     end_time=time(22, 45), price=13.00),
            # The Last Samurai: Legacy
            Showtime(movie_id=movies[4].movie_id, screen_id=screens[1].screen_id,
                     show_date=today + timedelta(days=2), start_time=time(15, 0),
                     end_time=time(17, 20), price=12.00),
            # Midnight in Paris 2
            Showtime(movie_id=movies[5].movie_id, screen_id=screens[5].screen_id,
                     show_date=today + timedelta(days=3), start_time=time(19, 30),
                     end_time=time(21, 20), price=11.50),
            # Comedy Central Live
            Showtime(movie_id=movies[6].movie_id, screen_id=screens[4].screen_id,
                     show_date=today + timedelta(days=1), start_time=time(20, 0),
                     end_time=time(21, 35), price=10.00),
            # Whispers of the Forest
            Showtime(movie_id=movies[7].movie_id, screen_id=screens[2].screen_id,
                     show_date=today + timedelta(days=1), start_time=time(22, 0),
                     end_time=time(23, 58), price=13.50),
        ]
        db.session.add_all(showtimes)
        db.session.flush()

        # ── 6. Customers ──
        def hash_pw(pw):
            return bcrypt.hashpw(pw.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        customers = [
            Customer(name='Admin User', email='admin@cinebook.com',
                     phone='555-000-0000', password_hash=hash_pw('admin123'),
                     is_admin=True),
            Customer(name='Alice Johnson', email='alice@example.com',
                     phone='555-111-1111', password_hash=hash_pw('password')),
            Customer(name='Bob Smith', email='bob@example.com',
                     phone='555-222-2222', password_hash=hash_pw('password')),
            Customer(name='Carol Williams', email='carol@example.com',
                     phone='555-333-3333', password_hash=hash_pw('password')),
            Customer(name='David Brown', email='david@example.com',
                     phone='555-444-4444', password_hash=hash_pw('password')),
        ]
        db.session.add_all(customers)
        db.session.flush()

        # ── 7. Concessions ──
        concessions = [
            Concession(name='Small Popcorn', category='Snacks', price=5.50, availability=True),
            Concession(name='Large Popcorn', category='Snacks', price=8.00, availability=True),
            Concession(name='Nachos with Cheese', category='Snacks', price=6.50, availability=True),
            Concession(name='Hot Dog', category='Snacks', price=4.50, availability=True),
            Concession(name='Small Soda', category='Beverages', price=3.50, availability=True),
            Concession(name='Large Soda', category='Beverages', price=5.00, availability=True),
            Concession(name='Bottled Water', category='Beverages', price=2.50, availability=True),
            Concession(name='Iced Coffee', category='Beverages', price=4.00, availability=True),
            Concession(name='Candy Bar', category='Snacks', price=3.00, availability=True),
            Concession(name='Ice Cream Cup', category='Desserts', price=5.00, availability=True),
        ]
        db.session.add_all(concessions)
        db.session.flush()

        # ── 8. Sample Bookings ──
        # Get seats for Screen 1 (first screen)
        screen1_seats = Seat.query.filter_by(screen_id=screens[0].screen_id).order_by(Seat.seat_row, Seat.seat_number).all()

        # Alice books 2 tickets for Dark Knight (showtime 1)
        booking1 = Booking(
            customer_id=customers[1].customer_id,
            showtime_id=showtimes[0].showtime_id,
            booking_date=datetime.now() - timedelta(hours=2),
            total_amount=41.50,
            status='Confirmed'
        )
        db.session.add(booking1)
        db.session.flush()

        ticket1 = Ticket(booking_id=booking1.booking_id, seat_id=screen1_seats[0].seat_id, price=15.00)
        ticket2 = Ticket(booking_id=booking1.booking_id, seat_id=screen1_seats[1].seat_id, price=15.00)
        db.session.add_all([ticket1, ticket2])

        payment1 = Payment(booking_id=booking1.booking_id, amount=41.50,
                           payment_method='Credit Card', status='Success')
        db.session.add(payment1)

        co1 = ConcessionOrder(booking_id=booking1.booking_id,
                              concession_id=concessions[1].concession_id,
                              quantity=1, subtotal=8.00)
        co2 = ConcessionOrder(booking_id=booking1.booking_id,
                              concession_id=concessions[4].concession_id,
                              quantity=1, subtotal=3.50)
        db.session.add_all([co1, co2])

        # Bob books 3 tickets for Inception (showtime 4)
        screen2_seats = Seat.query.filter_by(screen_id=screens[1].screen_id).order_by(Seat.seat_row, Seat.seat_number).all()

        booking2 = Booking(
            customer_id=customers[2].customer_id,
            showtime_id=showtimes[3].showtime_id,
            booking_date=datetime.now() - timedelta(hours=1),
            total_amount=37.50,
            status='Confirmed'
        )
        db.session.add(booking2)
        db.session.flush()

        for i in range(3):
            db.session.add(Ticket(booking_id=booking2.booking_id,
                                  seat_id=screen2_seats[i].seat_id, price=12.50))

        payment2 = Payment(booking_id=booking2.booking_id, amount=37.50,
                           payment_method='UPI', status='Success')
        db.session.add(payment2)

        # Carol makes a cancelled booking
        booking3 = Booking(
            customer_id=customers[3].customer_id,
            showtime_id=showtimes[5].showtime_id,
            booking_date=datetime.now() - timedelta(days=1),
            total_amount=11.00,
            status='Cancelled'
        )
        db.session.add(booking3)
        db.session.flush()

        hall1_seats = Seat.query.filter_by(screen_id=screens[5].screen_id).order_by(Seat.seat_row, Seat.seat_number).all()
        db.session.add(Ticket(booking_id=booking3.booking_id,
                              seat_id=hall1_seats[0].seat_id, price=11.00))
        payment3 = Payment(booking_id=booking3.booking_id, amount=11.00,
                           payment_method='Debit Card', status='Refunded')
        db.session.add(payment3)

        db.session.commit()

        # Print summary
        print('Database seeded successfully!')
        print(f'  Movies:           {Movie.query.count()}')
        print(f'  Theaters:         {Theater.query.count()}')
        print(f'  Screens:          {Screen.query.count()}')
        print(f'  Seats:            {Seat.query.count()}')
        print(f'  Showtimes:        {Showtime.query.count()}')
        print(f'  Customers:        {Customer.query.count()}')
        print(f'  Bookings:         {Booking.query.count()}')
        print(f'  Tickets:          {Ticket.query.count()}')
        print(f'  Payments:         {Payment.query.count()}')
        print(f'  Concessions:      {Concession.query.count()}')
        print(f'  ConcessionOrders: {ConcessionOrder.query.count()}')
        print()
        print('Login credentials:')
        print('  Admin:    admin@cinebook.com / admin123')
        print('  Customer: alice@example.com / password')
        print('  Customer: bob@example.com / password')


if __name__ == '__main__':
    seed()
