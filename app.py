from flask import Flask, render_template, request, redirect
import sqlite3
import string, random
import os

app = Flask(__name__)
DB_FILE = 'urls.db'

# Create DB if it doesn't exist
if not os.path.exists(DB_FILE):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE urls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            long_url TEXT NOT NULL,
            short_code TEXT NOT NULL UNIQUE
        )
    ''')
    conn.commit()
    conn.close()

# Generate random short code
def generate_short_code(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

# Home page
@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        long_url = request.form['long_url'].strip()
        if not long_url.startswith('http'):
            long_url = 'https://' + long_url

        # Generate unique short code
        short_code = generate_short_code()
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        while True:
            c.execute("SELECT * FROM urls WHERE short_code=?", (short_code,))
            if c.fetchone() is None:
                break
            short_code = generate_short_code()
        c.execute("INSERT INTO urls (long_url, short_code) VALUES (?, ?)", (long_url, short_code))
        conn.commit()
        conn.close()

        short_url = request.host_url + short_code
        return render_template('result.html', long_url=long_url, short_url=short_url)
    return render_template('index.html')

# Redirect short URL
@app.route('/<short_code>')
def redirect_short(short_code):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT long_url FROM urls WHERE short_code=?", (short_code,))
    row = c.fetchone()
    conn.close()
    if row:
        return redirect(row[0])
    else:
        return "URL not found", 404

if __name__ == '__main__':
    app.run(debug=True, port=5001)
     