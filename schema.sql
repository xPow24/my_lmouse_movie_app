DROP TABLE IF EXISTS movies;
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    avatar TEXT DEFAULT 'default.jpg'
);

CREATE TABLE movies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    genre TEXT NOT NULL,
    price REAL NOT NULL,
    showtime TEXT NOT NULL
);

CREATE TABLE bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    movie_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    seats INTEGER NOT NULL,
    FOREIGN KEY (movie_id) REFERENCES movies (id),
    FOREIGN KEY (user_id) REFERENCES users (id)
);

INSERT INTO movies (title, genre, price, showtime) VALUES 
('The Matrix', 'Sci-Fi', 12.50, '18:00'),
('Inception', 'Sci-Fi', 14.00, '20:00'),
('The Lion King', 'Animation', 10.00, '16:00'),
('Avengers: Endgame', 'Action', 15.00, '19:30');