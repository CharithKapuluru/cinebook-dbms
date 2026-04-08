from flask import Blueprint, render_template, request
from app.models import Movie, Showtime, Screen, Theater
from datetime import date

movies_bp = Blueprint('movies', __name__)


@movies_bp.route('/')
def index():
    genre = request.args.get('genre', '')
    language = request.args.get('language', '')
    search = request.args.get('search', '')

    query = Movie.query
    if genre:
        query = query.filter(Movie.genre == genre)
    if language:
        query = query.filter(Movie.language == language)
    if search:
        query = query.filter(Movie.title.ilike(f'%{search}%'))

    movies = query.order_by(Movie.release_date.desc()).all()

    genres = sorted(set(m.genre for m in Movie.query.all()))
    languages = sorted(set(m.language for m in Movie.query.all()))

    return render_template('index.html', movies=movies, genres=genres,
                           languages=languages, selected_genre=genre,
                           selected_language=language, search=search)


@movies_bp.route('/movie/<int:movie_id>')
def movie_detail(movie_id):
    movie = Movie.query.get_or_404(movie_id)
    showtimes = (Showtime.query
                 .filter(Showtime.movie_id == movie_id,
                         Showtime.show_date >= date.today())
                 .order_by(Showtime.show_date, Showtime.start_time)
                 .all())

    showtime_data = []
    for st in showtimes:
        screen = Screen.query.get(st.screen_id)
        theater = Theater.query.get(screen.theater_id)
        showtime_data.append({
            'showtime': st,
            'screen': screen,
            'theater': theater,
        })

    return render_template('movie_detail.html', movie=movie, showtime_data=showtime_data)
