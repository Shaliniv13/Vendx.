# ShopConnect — E-Commerce Web Application
### Final Year Project | Flask + MySQL + Socket.IO

---

## 📌 Project Overview

ShopConnect is a hyperlocal e-commerce platform that connects buyers with local shop owners.  
Users can search for products by city, view shop profiles, and chat directly with shop owners in real time.

---

## 🛠️ Tech Stack

| Layer       | Technology                     |
|-------------|-------------------------------|
| Backend     | Python 3.x, Flask             |
| Database    | MySQL (via flask-mysql)        |
| Real-time   | Flask-SocketIO, Socket.IO      |
| Frontend    | Bootstrap 4.5, Font Awesome 5  |
| Security    | Werkzeug password hashing      |

---

## 🚀 Setup Instructions

### 1. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 2. Set up MySQL database

- Start your MySQL server (e.g., via XAMPP or MySQL Workbench)
- Open MySQL and run the schema file:

```sql
SOURCE db/schema.sql;
```

### 3. Configure database credentials

Open `app.py` and update these lines if needed:

```python
app.config['MYSQL_DATABASE_USER'] = 'root'
app.config['MYSQL_DATABASE_PASSWORD'] = ''        # Your MySQL password
app.config['MYSQL_DATABASE_DB'] = 'ecom_python'
app.config['MYSQL_DATABASE_HOST'] = 'localhost'
```

### 4. Run the application

```bash
python app.py
```

Open your browser at: **http://localhost:5000**

---

## 👤 User Roles

### 🛍️ Regular User
- Register / Login
- Search shops by product and city (e.g., "textiles in trichy")
- View shop details and contact info
- Chat with shop owners via real-time messaging
- View message history

### 🏪 Shop Owner
- Register with shop details (name, products, city, image)
- Login and manage shop profile
- Update shop information (name, products, city, description)
- View and reply to customer messages

---

## 📂 Project Structure

```
ecommerce/
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── db/
│   └── schema.sql          # MySQL database schema
├── static/
│   ├── css/
│   │   └── style.css       # Main stylesheet
│   └── images/             # Slider images
├── templates/
│   ├── layout.html         # Base template (all pages inherit this)
│   ├── index.html          # Homepage
│   ├── user_login.html     # User login
│   ├── user_register.html  # User registration
│   ├── customer_login.html # Owner login
│   ├── customer_register.html  # Owner registration
│   ├── search.html         # Search page
│   ├── search_results.html # Search results
│   ├── viewprofile.html    # Owner profile view
│   ├── update_profile.html # Owner profile edit
│   ├── chat_with_owner.html# Real-time chat
│   ├── mesage.html         # Owner messages inbox
│   ├── usermesage.html     # User messages inbox
│   ├── 404.html            # 404 error page
│   └── 500.html            # 500 error page
└── uploads/                # Shop images uploaded by owners
```

---

## 🔑 Key Features

- ✅ Dual registration — separate flows for users and shop owners
- ✅ Secure password hashing using Werkzeug (bcrypt-based)
- ✅ Username uniqueness validation on registration
- ✅ Real-time chat using Flask-SocketIO
- ✅ Smart search — supports "product in city" format  
- ✅ File upload with type and size validation
- ✅ Session-based authentication with proper logout
- ✅ Flash messages for user feedback throughout
- ✅ Responsive Bootstrap UI — works on mobile and desktop
- ✅ Custom 404 and 500 error pages
- ✅ Modular templates via Jinja2 inheritance

---

## 📝 Notes for Submission

- All passwords are stored as **hashed strings** (not plain text)
- Existing accounts in the old project used plain-text passwords — re-register via the UI to create properly hashed accounts
- The `uploads/` folder is created automatically; ensure write permissions
- For production, set `DEBUG = False` and use a proper `SECRET_KEY`

---

*Developed as a Final Year Project — 2024*
