from flask import Flask, render_template, request, redirect, url_for, flash, session, send_from_directory
from flaskext.mysql import MySQL
from flask_socketio import SocketIO, emit
import secrets
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash, generate_password_hash
import os
from datetime import datetime
import re

app = Flask(__name__)
app.config['SECRET_KEY'] = 'ecommerce_final_year_project_secret_key_2024'

# MySQL configurations
app.config['MYSQL_DATABASE_USER'] = 'root'
app.config['MYSQL_DATABASE_PASSWORD'] = ''
app.config['MYSQL_DATABASE_DB'] = 'ecom_python'
app.config['MYSQL_DATABASE_HOST'] = 'localhost'
app.config['MYSQL_DATABASE_AUTOCOMMIT'] = True

mysql = MySQL(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Upload configurations
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def get_db():
    return mysql.get_db()


# ─────────────────────────── HOME ───────────────────────────

@app.route('/')
def index():
    return render_template('index.html')


# ─────────────────────────── UPLOADS ───────────────────────────

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


# ─────────────────────────── USER AUTH ───────────────────────────

@app.route('/user/register', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['name'].strip()
        email = request.form['emailid'].strip()
        contact_no = request.form['contactno'].strip()
        username = request.form['username'].strip()
        password = request.form['password']
        confirm_password = request.form.get('confirm_password', '')

        # Validation
        if not all([name, email, contact_no, username, password]):
            flash('All fields are required.', 'danger')
            return render_template('user_register.html')

        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('user_register.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return render_template('user_register.html')

        hashed_pw = generate_password_hash(password)

        try:
            cursor = get_db().cursor()
            # Check if username already exists
            cursor.execute("SELECT id FROM usertbl WHERE username = %s", (username,))
            if cursor.fetchone():
                flash('Username already taken. Please choose another.', 'danger')
                cursor.close()
                return render_template('user_register.html')

            cursor.execute(
                "INSERT INTO usertbl (Name, Emailid, contactno, username, password) VALUES (%s, %s, %s, %s, %s)",
                (name, email, contact_no, username, hashed_pw)
            )
            get_db().commit()
            cursor.close()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('user_login'))
        except Exception as e:
            flash(f'Registration failed: {str(e)}', 'danger')

    return render_template('user_register.html')


@app.route('/user/login', methods=['GET', 'POST'])
def user_login():
    if 'user_id' in session:
        return redirect(url_for('search'))

    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']

        try:
            cursor = get_db().cursor()
            cursor.execute('SELECT * FROM usertbl WHERE username = %s', (username,))
            user = cursor.fetchone()
            cursor.close()

            if user and check_password_hash(user[5], password):
                session['user_id'] = user[0]
                session['username'] = username
                session['user_name'] = user[1]
                flash(f'Welcome back, {user[1]}!', 'success')
                return redirect(url_for('search'))
            else:
                flash('Invalid username or password.', 'danger')
        except Exception as e:
            flash(f'Login error: {str(e)}', 'danger')

    return render_template('user_login.html')


# ─────────────────────────── OWNER AUTH ───────────────────────────

@app.route('/owner/register', methods=['GET', 'POST'])
def ownersignup():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('Shop image is required.', 'danger')
            return render_template('customer_register.html')

        file = request.files['file']
        if file.filename == '':
            flash('Please select a shop image.', 'danger')
            return render_template('customer_register.html')

        if not allowed_file(file.filename):
            flash('Allowed image types: png, jpg, jpeg.', 'danger')
            return render_template('customer_register.html')

        name = request.form['name'].strip()
        shopname = request.form['shopname'].strip()
        contact_no = request.form['contactno'].strip()
        username = request.form['username'].strip()
        password = request.form['password']
        confirm_password = request.form.get('confirm_password', '')
        product = request.form['product'].strip()
        city = request.form['city'].strip()
        desc = request.form['desc'].strip()

        if not all([name, shopname, contact_no, username, password, product, city]):
            flash('All fields are required.', 'danger')
            return render_template('customer_register.html')

        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('customer_register.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return render_template('customer_register.html')

        hashed_pw = generate_password_hash(password)

        try:
            cursor = get_db().cursor()
            cursor.execute("SELECT id FROM customer_tbl WHERE username = %s", (username,))
            if cursor.fetchone():
                flash('Username already taken.', 'danger')
                cursor.close()
                return render_template('customer_register.html')

            filename = secure_filename(file.filename)
            # Make filename unique
            base, ext = os.path.splitext(filename)
            filename = f"{base}_{secrets.token_hex(4)}{ext}"
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

            cursor.execute(
                "INSERT INTO customer_tbl (Name, Shopname, shop_image, contactno, username, password, products, city, product_desc) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (name, shopname, filename, contact_no, username, hashed_pw, product, city, desc)
            )
            get_db().commit()
            cursor.close()
            flash('Shop registered successfully! Please login.', 'success')
            return redirect(url_for('owner_login'))
        except Exception as e:
            flash(f'Registration failed: {str(e)}', 'danger')

    return render_template('customer_register.html')


@app.route('/owner/login', methods=['GET', 'POST'])
def owner_login():
    if 'owner_id' in session:
        return redirect(url_for('view_profile'))

    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']

        try:
            cursor = get_db().cursor()
            cursor.execute('SELECT * FROM customer_tbl WHERE username = %s', (username,))
            user = cursor.fetchone()
            cursor.close()

            if user and check_password_hash(user[6], password):
                session['owner_id'] = user[0]
                session['username'] = username
                session['shop_name'] = user[2]
                flash(f'Welcome, {user[1]}!', 'success')
                return redirect(url_for('view_profile'))
            else:
                flash('Invalid username or password.', 'danger')
        except Exception as e:
            flash(f'Login error: {str(e)}', 'danger')

    return render_template('customer_login.html')


# ─────────────────────────── LOGOUT ───────────────────────────

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('index'))


# ─────────────────────────── SEARCH ───────────────────────────

@app.route('/search', methods=['GET', 'POST'])
def search():
    if 'user_id' not in session and 'owner_id' not in session:
        flash('Please login to search.', 'warning')
        return redirect(url_for('user_login'))
    return render_template('search.html')


@app.route('/searchresult', methods=['GET', 'POST'])
def searchresult():
    if 'user_id' not in session and 'owner_id' not in session:
        flash('Please login to search.', 'warning')
        return redirect(url_for('user_login'))

    query = request.form.get('search_query', '').strip()
    results = []
    product_name = ''
    city_name = ''

    if query:
        if ' in ' in query.lower():
            parts = re.split(r'\s+in\s+', query, flags=re.IGNORECASE)
            product_name = parts[0].strip()
            city_name = parts[1].strip() if len(parts) > 1 else ''
        else:
            product_name = query
            city_name = ''

        try:
            cursor = get_db().cursor()
            if city_name:
                sql = "SELECT * FROM customer_tbl WHERE products LIKE %s AND city LIKE %s"
                cursor.execute(sql, (f'%{product_name}%', f'%{city_name}%'))
            else:
                sql = "SELECT * FROM customer_tbl WHERE products LIKE %s"
                cursor.execute(sql, (f'%{product_name}%',))
            results = cursor.fetchall()
            cursor.close()
        except Exception as e:
            flash(f'Search error: {str(e)}', 'danger')

    return render_template('search_results.html', results=results,
                           product_name=product_name, city_name=city_name, query=query)


# ─────────────────────────── OWNER PROFILE ───────────────────────────

@app.route('/profile')
def view_profile():
    if 'owner_id' not in session:
        flash('Please login as a shop owner.', 'warning')
        return redirect(url_for('owner_login'))

    username = session.get('username')
    try:
        cursor = get_db().cursor()
        cursor.execute('SELECT * FROM customer_tbl WHERE username = %s', (username,))
        user = cursor.fetchone()
        cursor.close()
    except Exception as e:
        flash(f'Error loading profile: {str(e)}', 'danger')
        user = None

    return render_template('viewprofile.html', user=user)


@app.route('/profile/update', methods=['GET', 'POST'])
def update_profile():
    if 'owner_id' not in session:
        flash('Please login as a shop owner.', 'warning')
        return redirect(url_for('owner_login'))

    username = session.get('username')

    if request.method == 'POST':
        shopname = request.form.get('shopname', '').strip()
        name = request.form.get('name', '').strip()
        contactno = request.form.get('contactno', '').strip()
        products = request.form.get('products', '').strip()
        city = request.form.get('city', '').strip()
        desc = request.form.get('desc', '').strip()

        try:
            cursor = get_db().cursor()
            cursor.execute(
                "UPDATE customer_tbl SET shopname=%s, Name=%s, contactno=%s, products=%s, city=%s, product_desc=%s WHERE username=%s",
                (shopname, name, contactno, products, city, desc, username)
            )
            get_db().commit()
            cursor.close()
            session['shop_name'] = shopname
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('view_profile'))
        except Exception as e:
            flash(f'Update failed: {str(e)}', 'danger')

    try:
        cursor = get_db().cursor()
        cursor.execute("SELECT * FROM customer_tbl WHERE username = %s", (username,))
        user = cursor.fetchone()
        cursor.close()
    except Exception as e:
        flash(f'Error loading profile: {str(e)}', 'danger')
        user = None

    return render_template('update_profile.html', user=user)


# ─────────────────────────── MESSAGING ───────────────────────────

@app.route('/chat/<int:owner_id>')
def chat_with_owner(owner_id):
    if 'user_id' not in session:
        flash('Please login to chat with shop owners.', 'warning')
        return redirect(url_for('user_login'))

    try:
        cursor = get_db().cursor()
        cursor.execute("SELECT * FROM customer_tbl WHERE id = %s", (owner_id,))
        shop_owner = cursor.fetchone()

        # Fetch chat history between this user and owner
        user_id = session['user_id']
        cursor.execute(
            """SELECT m.*, 
               CASE WHEN m.sender_id = %s THEN 'user' ELSE 'owner' END as sender_type
               FROM messages m 
               WHERE (m.sender_id = %s AND m.receiver_id = %s) 
                  OR (m.sender_id = %s AND m.receiver_id = %s)
               ORDER BY m.timestamp ASC""",
            (str(user_id), str(user_id), owner_id, str(owner_id), user_id)
        )
        chat_history = cursor.fetchall()
        cursor.close()
    except Exception as e:
        flash(f'Error loading chat: {str(e)}', 'danger')
        shop_owner = None
        chat_history = []

    if shop_owner:
        return render_template('chat_with_owner.html', owner=shop_owner, chat_history=chat_history)
    else:
        flash('Shop not found.', 'danger')
        return redirect(url_for('search'))


@app.route('/messages')
def view_messages():
    if 'owner_id' not in session:
        flash('Please login as an owner to view messages.', 'danger')
        return redirect(url_for('owner_login'))

    owner_id = session['owner_id']
    try:
        cursor = get_db().cursor()
        cursor.execute(
            'SELECT m.*, u.Name as sender_name FROM messages m LEFT JOIN usertbl u ON m.sender_id = u.id WHERE m.receiver_id = %s OR m.sender_id = %s ORDER BY m.timestamp DESC',
            (owner_id, str(owner_id))
        )
        messages = cursor.fetchall()
        cursor.close()
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
        messages = []

    return render_template('mesage.html', messages=messages)


@app.route('/usermessages')
def view_usermessages():
    if 'user_id' not in session:
        flash('Please login to view messages.', 'danger')
        return redirect(url_for('user_login'))

    user_id = session['user_id']
    try:
        cursor = get_db().cursor()
        cursor.execute(
            'SELECT * FROM messages WHERE receiver_id = %s OR sender_id = %s ORDER BY timestamp DESC',
            (user_id, str(user_id))
        )
        messages = cursor.fetchall()
        cursor.close()
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
        messages = []

    return render_template('usermesage.html', messages=messages)


@app.route('/reply/<int:message_id>', methods=['POST'])
def reply(message_id):
    if 'owner_id' not in session:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('owner_login'))

    owner_id = session['owner_id']
    reply_content = request.form.get('message_content', '').strip()

    if not reply_content:
        flash('Reply cannot be empty.', 'danger')
        return redirect(url_for('view_messages'))

    try:
        cursor = get_db().cursor()
        cursor.execute('SELECT * FROM messages WHERE id = %s', (message_id,))
        message = cursor.fetchone()
        if message:
            user_id = message[1]
            cursor.execute(
                "INSERT INTO messages (sender_id, receiver_id, message_content, is_read) VALUES (%s, %s, %s, %s)",
                (str(owner_id), user_id, reply_content, 'False')
            )
            cursor.execute("UPDATE messages SET is_read = 'True' WHERE id = %s", (message_id,))
            get_db().commit()
            flash('Reply sent successfully!', 'success')
        else:
            flash('Message not found.', 'danger')
        cursor.close()
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')

    return redirect(url_for('view_messages'))


@app.route('/userreply/<int:message_id>', methods=['POST'])
def userreply(message_id):
    if 'user_id' not in session:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('user_login'))

    user_id = session['user_id']
    reply_content = request.form.get('message_content', '').strip()

    if not reply_content:
        flash('Reply cannot be empty.', 'danger')
        return redirect(url_for('view_usermessages'))

    try:
        cursor = get_db().cursor()
        cursor.execute('SELECT * FROM messages WHERE id = %s', (message_id,))
        message = cursor.fetchone()
        if message:
            owner_id = message[2]
            cursor.execute(
                "INSERT INTO messages (sender_id, receiver_id, message_content, is_read) VALUES (%s, %s, %s, %s)",
                (str(user_id), owner_id, reply_content, 'False')
            )
            cursor.execute("UPDATE messages SET is_read = 'True' WHERE id = %s", (message_id,))
            get_db().commit()
            flash('Reply sent!', 'success')
        else:
            flash('Message not found.', 'danger')
        cursor.close()
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')

    return redirect(url_for('view_usermessages'))


# ─────────────────────────── SOCKET.IO ───────────────────────────

@socketio.on('send_message')
def handle_message(message_data):
    sender_id = session.get('user_id')
    receiver_id = message_data.get('receiver_id')
    message_content = message_data.get('message', '').strip()

    if not message_content:
        return

    try:
        cursor = get_db().cursor()
        cursor.execute(
            "INSERT INTO messages (sender_id, receiver_id, message_content, is_read) VALUES (%s, %s, %s, %s)",
            (str(sender_id), receiver_id, message_content, 'False')
        )
        get_db().commit()
        cursor.close()

        emit('receive_message', {
            'message': message_content,
            'sender_id': sender_id,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M')
        }, broadcast=True)
    except Exception as e:
        print(f"Socket error: {e}")


# ─────────────────────────── ERROR HANDLERS ───────────────────────────

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(500)
def server_error(e):
    return render_template('500.html'), 500


if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
