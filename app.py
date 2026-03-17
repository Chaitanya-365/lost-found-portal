from flask import Flask, render_template, request, redirect, session, url_for, jsonify
import sqlite3
import os
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date
import re
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'your_secret_key_here_change_in_production')
UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'static/uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
DATABASE = os.getenv('DATABASE_URL', 'lost_found_portal.db').replace('sqlite:///', '')

# Create upload directory if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def format_date(date_string):
    """Format date string for display"""
    if not date_string:
        return 'N/A'
    try:
        # Try to parse the date and format it nicely
        if 'T' in date_string:  # ISO format
            from datetime import datetime
            dt = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
            return dt.strftime('%B %d, %Y')
        else:
            return date_string
    except:
        return date_string

app.jinja_env.filters['format_date'] = format_date

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            phone TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT NOT NULL,
            description TEXT,
            category TEXT,
            location_found TEXT,
            location_lost TEXT,
            date_found DATE,
            date_lost DATE,
            status TEXT DEFAULT 'lost' CHECK(status IN ('lost', 'found', 'claimed')),
            image_filename TEXT,
            user_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS claims (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER,
            claimant_id INTEGER,
            claim_description TEXT,
            status TEXT DEFAULT 'pending' CHECK(status IN ('pending', 'approved', 'rejected')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (item_id) REFERENCES items (id),
            FOREIGN KEY (claimant_id) REFERENCES users (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def smart_match_items(item_name, description, current_item_id):
    """Smart matching algorithm for lost and found items"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Extract keywords from item name and description
    keywords = re.findall(r'\b\w+\b', item_name.lower() + ' ' + description.lower())
    keywords = [kw for kw in keywords if len(kw) > 2]  # Filter out short words
    
    potential_matches = []
    
    # Search for items with opposite status
    for keyword in keywords:
        cursor.execute("""
            SELECT * FROM items 
            WHERE (item_name LIKE ? OR description LIKE ?) 
            AND status != 'claimed'
            AND id != ?
            ORDER BY created_at DESC
        """, (f'%{keyword}%', f'%{keyword}%', current_item_id))
        
        matches = cursor.fetchall()
        potential_matches.extend(matches)
    
    # Remove duplicates and score matches
    unique_matches = {}
    for match in potential_matches:
        if match['id'] not in unique_matches:
            unique_matches[match['id']] = dict(match)
            match_score = sum(1 for kw in keywords if kw in match['item_name'].lower() or kw in match['description'].lower())
            unique_matches[match['id']]['match_score'] = match_score
    
    conn.close()
    return sorted(unique_matches.values(), key=lambda x: x['match_score'], reverse=True)[:5]

@app.route('/')
def index():
    search_query = request.args.get('search', '')
    category_filter = request.args.get('category', '')
    status_filter = request.args.get('status', '')
    location_filter = request.args.get('location', '')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Build dynamic query
    base_query = '''
        SELECT i.*, u.name as user_name 
        FROM items i 
        JOIN users u ON i.user_id = u.id 
        WHERE 1=1
    '''
    params = []
    
    if search_query:
        base_query += " AND (i.item_name LIKE ? OR i.description LIKE ?)"
        params.extend([f'%{search_query}%', f'%{search_query}%'])
    
    if category_filter:
        base_query += " AND i.category = ?"
        params.append(category_filter)
    
    if status_filter:
        base_query += " AND i.status = ?"
        params.append(status_filter)
    
    if location_filter:
        base_query += " AND (i.location_found LIKE ? OR i.location_lost LIKE ?)"
        params.extend([f'%{location_filter}%', f'%{location_filter}%'])
    
    base_query += " ORDER BY i.created_at DESC"
    
    cursor.execute(base_query, params)
    items = [dict(row) for row in cursor.fetchall()]
    
    # Get categories for filter
    cursor.execute("SELECT DISTINCT category FROM items WHERE category IS NOT NULL AND category != ''")
    categories = [row['category'] for row in cursor.fetchall()]
    
    conn.close()
    
    return render_template('index.html', items=items, categories=categories, 
                         search_query=search_query, category_filter=category_filter,
                         status_filter=status_filter, location_filter=location_filter)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        password = generate_password_hash(request.form['password'])
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO users (name, email, password, phone) VALUES (?, ?, ?, ?)",
                           (name, email, password, phone))
            conn.commit()
            conn.close()
            return redirect('/login')
        except sqlite3.IntegrityError:
            return 'Email already exists!'
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password_input = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        user = cursor.fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password_input):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            return redirect('/')
        else:
            return 'Invalid credentials'
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

@app.route('/add', methods=['GET', 'POST'])
def add_item():
    if 'user_id' not in session:
        return redirect('/login')
    
    if request.method == 'POST':
        item_name = request.form['item_name']
        description = request.form['description']
        category = request.form['category']
        status = request.form['status']
        location_found = request.form.get('location_found', '')
        location_lost = request.form.get('location_lost', '')
        date_found = request.form.get('date_found', '')
        date_lost = request.form.get('date_lost', '')
        image = request.files['image']
        
        filename = None
        if image and image.filename != '':
            filename = secure_filename(image.filename)
            image.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO items (item_name, description, category, status, location_found, 
                             location_lost, date_found, date_lost, image_filename, user_id) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (item_name, description, category, status, location_found, location_lost,
              date_found if date_found else None, date_lost if date_lost else None, 
              filename, session['user_id']))
        
        conn.commit()
        conn.close()
        return redirect('/')
    
    return render_template('add_item.html')

@app.route('/item/<int:item_id>')
def view_item(item_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT i.*, u.name as user_name, u.email as user_email 
        FROM items i 
        JOIN users u ON i.user_id = u.id 
        WHERE i.id = ?
    """, (item_id,))
    row = cursor.fetchone()
    
    if not row:
        return redirect('/')
    
    item = dict(row)
    
    # Get similar items
    similar_items = smart_match_items(item['item_name'], item['description'], item_id)
    similar_items = [i for i in similar_items if i['status'] != item['status']]
    
    conn.close()
    
    return render_template('item_detail.html', item=item, similar_items=similar_items)

@app.route('/claim/<int:item_id>', methods=['GET', 'POST'])
def claim_item(item_id):
    if 'user_id' not in session:
        return redirect('/login')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        claim_description = request.form['claim_description']
        
        cursor.execute("""
            INSERT INTO claims (item_id, claimant_id, claim_description) 
            VALUES (?, ?, ?)
        """, (item_id, session['user_id'], claim_description))
        
        # Update item status to claimed
        cursor.execute("UPDATE items SET status = 'claimed' WHERE id = ?", (item_id,))
        
        conn.commit()
        conn.close()
        return redirect(f'/item/{item_id}')
    
    cursor.execute("SELECT * FROM items WHERE id = ?", (item_id,))
    row = cursor.fetchone()
    item = dict(row) if row else None
    conn.close()
    
    return render_template('claim_item.html', item=item)

@app.route('/my-items')
def my_items():
    if 'user_id' not in session:
        return redirect('/login')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT i.*, c.status as claim_status, c.claimant_id 
        FROM items i 
        LEFT JOIN claims c ON i.id = c.item_id 
        WHERE i.user_id = ? 
        ORDER BY i.created_at DESC
    """, (session['user_id'],))
    items = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    return render_template('my_items.html', items=items)

# Initialize database on startup
init_db()

# Production configuration
if __name__ == '__main__':
    # Development mode
    app.run(debug=True)
else:
    # Production mode
    app.config['DEBUG'] = False
