from flask import Flask, render_template, request, flash, session, redirect, url_for
import sqlite3
import hashlib 

app = Flask(__name__)
app.secret_key = "lksdbdksadb sakdaslkjdsajkdh ajskdh sakjdsajdhasldhlajsh"

def get_db():
    conn = sqlite3.connect('skills.db')
    conn.row_factory = sqlite3.Row 
    return conn 


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def init_db():
    conn = get_db()
    cursor = conn.cursor() 

    cursor.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT UNIQUE NOT NULL,
                        email TEXT UNIQUE NOT NULL,
                        password_hash TEXT NOT NULL,
                        full_name TEXT NOT NULL,
                        bio TEXT, 
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                   """)
    
    cursor.execute("""
                    CREATE TABLE IF NOT EXISTS skills (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        skill_name TEXT NOT NULL,
                        skill_level TEXT CHECK(skill_level IN ('Beginner', 'Intermediate', 'Advanced', 'Expert')) DEFAULT 'Intermediate',
                        description TEXT,
                        offering BOOLEAN DEFAULT 1,
                        seeking BOOLEAN DEFAULT 0,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
                        UNIQUE (user_id, skill_name)
                   )
                   """)
    
    cursor.execute("""
                    CREATE TABLE IF NOT EXISTS exchange_requests (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        requester_id INTEGER NOT NULL,
                        provider_id INTEGER NOT NULL,
                        requested_skill_id INTEGER NOT NULL,
                        offered_skill_id INTEGER,
                        message TEXT,
                        status TEXT CHECK(status IN ('pending', 'accepted', 'declined', 'cancelled')) DEFAULT 'pending',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (requester_id) REFERENCES users (id) ON DELETE CASCADE,
                        FOREIGN KEY (provider_id) REFERENCES users (id) ON DELETE CASCADE,
                        FOREIGN KEY (requested_skill_id) REFERENCES skills (id) ON DELETE CASCADE,
                        FOREIGN KEY (offered_skill_id) REFERENCES skills (id) ON DELETE SET NULL
                   )
                   """)
    
    conn.commit()
    conn.close()


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/browse_skills')
def browse_skills():
    return "browse_skills"

@app.route('/dashboard')
def dashboard():
    return "dashboard"

@app.route('/add_skill')
def add_skill():
    return "add_skill"

@app.route('/logout')
def logout():
    return 'logout'


@app.route('/test')
def test():
    return render_template('test.html')

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/register', methods=[ 'GET', 'POST' ])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        full_name = request.form['full_name']
        bio = request.form.get('bio', '')

        # Validate data
        if password != confirm_password:
            flash('Passwords fo not match', 'danger')
            return redirect(url_for('register'))
        if len(password) < 4:
            flash('Password must be at least 4 characters long', 'danger')
            return redirect(url_for('register'))
        
        conn = get_db()
        cursor = conn.cursor()
        
        user = cursor.execute("SELECT * FROM users WHERE username=? OR email=?", (username, email)).fetchone()
        if user:
            flash('Username and email must be unique, provided already exist', 'danger')
            conn.close()
            return redirect(url_for('register'))
        
        # OK, create new user
        password_hash = hash_password(password)
        cursor.execute("""
                        INSERT INTO users (username, email, password_hash, full_name, bio) 
                        VALUES (?,?,?,?,?)
                       """, (username, email, password_hash, full_name, bio))
        conn.commit()
        conn.close()

        flash('Registration successful, please login', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5001)