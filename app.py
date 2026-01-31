import os
import sqlite3
from flask import Flask, render_template, request, url_for, flash, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key'

UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists('static/uploads'):
    os.makedirs('static/uploads')

def allowed_file(filename):
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/login', methods = ('GET', 'POST'))
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        # user = conn.execute("SELECT * FROM users WHERE username = 'username'").fetchone()
        conn.close()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password!')

    return render_template('login.html')

@app.route('/register', methods = ('GET', 'POST'))
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        
        try:
            hashed_password = generate_password_hash(password)
            conn.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, hashed_password))
            conn.commit()
            conn.close()
            flash('Successful registration!')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('This username is used, try another one')

    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))    

@app.route('/profile', methods = ('GET', 'POST'))
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    
    if request.method == 'POST':
        if 'avatar' not in request.files:
            flash('No file part')
            return redirect(request.url)
            
        file = request.files['avatar']

        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)
            
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            
            conn.execute('UPDATE users SET avatar = ? WHERE id = ?', 
                         (filename, session['user_id']))
            conn.commit()
            flash('Avatar updated successfully!')

    user = conn.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    conn.close()
    
    return render_template('profile.html', user = user)

@app.route('/')
def index():
    if 'user_id' not in session:
        flash('Please log in to view movies!')
        return redirect(url_for('login'))

    conn = get_db_connection()
    movies = conn.execute('SELECT * FROM movies').fetchall()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    conn.close()

    return render_template('index.html', movies = movies, user = user)

@app.route('/book/<int:movie_id>', methods = ('GET', 'POST'))
def book(movie_id):
    if 'user_id' not in session:
        flash('Please login to book tickets')
        return redirect(url_for('login'))

    conn = get_db_connection()
    movie = conn.execute('SELECT * FROM movies WHERE id = ?', (movie_id,)).fetchone()

    if request.method == 'POST':
        seats = request.form['seats']

        if not seats:
            flash('Seat count are required!')
        else:
            conn.execute('INSERT INTO bookings (movie_id, user_id, seats) VALUES (?, ?, ?)',
                         (movie_id, session['user_id'], seats))
            conn.commit()
            conn.close()
            return redirect(url_for('my_bookings'))
    
    conn.close()
    return render_template('book.html', movie = movie)

@app.route('/bookings')
def my_bookings():
    if 'user_id' not in session:
        flash('Please log in to view your bookings')
        return redirect(url_for('login'))

    conn = get_db_connection()
    query = '''
        SELECT bookings.id, bookings.seats, movies.title, movies.showtime 
        FROM bookings
        JOIN movies ON bookings.movie_id = movies.id 
        JOIN users ON bookings.user_id = users.id
        WHERE users.id = ?
    '''
    bookings = conn.execute(query, (session['user_id'],)).fetchall()
    conn.close()
    return render_template('bookings.html', bookings = bookings)

if __name__ == '__main__':
    app.run(debug = True)
