from flask import Flask, render_template
import requests
import sqlite3

app = Flask(__name__)

# Create database
def init_db():
    conn = sqlite3.connect('quotes.db')
    c = conn.cursor()

    c.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quote TEXT,
            author TEXT
        )
    ''')

    conn.commit()
    conn.close()

init_db()

@app.route('/')
def home():
    # Fetch random quote
    response = requests.get(
    "https://api.quotable.io/random",
    verify=False
)

    if response.status_code == 200:
        data = response.json()
        quote = data['content']
        author = data['author']

        # Save to database
        conn = sqlite3.connect('quotes.db')
        c = conn.cursor()
        c.execute(
            "INSERT INTO history (quote, author) VALUES (?, ?)",
            (quote, author)
        )
        conn.commit()
        conn.close()
    else:
        quote = "Failed to load quote"
        author = ""

    # Get history
    conn = sqlite3.connect('quotes.db')
    c = conn.cursor()
    c.execute("SELECT quote, author FROM history ORDER BY id DESC LIMIT 10")
    history = c.fetchall()
    conn.close()

    return render_template(
        'index.html',
        quote=quote,
        author=author,
        history=history
    )

if __name__ == '__main__':
    app.run(debug=True)