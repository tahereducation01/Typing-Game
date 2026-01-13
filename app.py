from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
import time

app = Flask(__name__)
DATABASE = "typing_game.db"

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/templates/index.html')
def index():
    return render_template('index.html')

@app.route('/templates/game.html')
def game():
    return render_template('game.html')

@app.route('/templates/game2.html')
def game2():
    return render_template('game2.html')

@app.route('/templates/game3.html')
def game3():
    return render_template('game3.html')

@app.route('/templates/feedback.html')
def feedback():
    return render_template('feedback.html')

@app.route('/signup', methods=['POST'])
def signup():
    data = request.json
    conn = get_db()
    cur = conn.cursor()

    try:
        cur.execute(
            "INSERT INTO users (name, username, password) VALUES (?, ?, ?)",
            (data['name'], data['username'], data['password'])
        )
        conn.commit()
        return jsonify({
            "status": "success",
            "message": "Now let's play the game!",
            "redirect": url_for('game'),
            "username": data['username']
        })
    except sqlite3.IntegrityError:
        return jsonify({"status": "error", "message": "Username already exists"})
    finally:
        conn.close()

@app.route('/signin', methods=['POST'])
def signin():
    data = request.json
    conn = get_db()
    cur = conn.cursor()

    user = cur.execute(
        "SELECT username FROM users WHERE username = ? AND password = ?",
        (data['username'], data['password'])
    ).fetchone()

    conn.close()

    if user:
        return jsonify({"status": "success", "redirect": url_for('game'), "username": user['username']})
    return jsonify({"status": "error", "message": "Invalid credentials"})

@app.route('/save_score', methods=['POST'])
def save_score():
    data = request.json
    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "UPDATE users SET score = MAX(score, ?) WHERE username = ?",
        (data['score'], data['username'])
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Score updated"})

@app.route('/get_score')
def get_score():
    username = request.args.get("username")
    conn = get_db()
    cur = conn.cursor()

    row = cur.execute(
        "SELECT score FROM users WHERE username = ?",
        (username,)
    ).fetchone()

    conn.close()
    return jsonify({"high_score": row['score'] if row else 0})

@app.route('/submit_feedback', methods=['POST'])
def submit_feedback():
    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO feedback (name, message) VALUES (?, ?)",
        (request.form['name'], request.form['message'])
    )
    conn.commit()
    conn.close()

    time.sleep(2)
    return redirect(url_for('index'))

@app.route('/get_feedback')
def get_feedback():
    conn = get_db()
    rows = conn.execute("SELECT name, message FROM feedback").fetchall()
    conn.close()

    return {"feedbacks": [dict(r) for r in rows]}

if __name__ == "__main__":
    app.run(debug=True)
