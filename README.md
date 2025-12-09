# 🎅 Secret Santa with a Dare - Web Application

A lightweight, fun web application for organizing Secret Santa gift exchanges with your team. Built with FastAPI, SQLAlchemy, and session-based authentication.

## 🌟 Features

### Authentication & Security
- 🔐 Secure login with bcrypt password hashing
- 🍪 Cookie-based session management
- 👤 Admin and player role separation
- 🔑 Password reset functionality for admins

### Admin Features
- 📊 Dashboard with real-time statistics
  - Total users count
  - Users who viewed assignments
  - Users who haven't viewed yet
- ➕ Add new users with auto-generated passwords
- 🔄 Generate/regenerate Secret Santa assignments
- 🔑 Reset user passwords when forgotten
- 👥 User overview with status tracking

### Player Features
- 🎁 View Secret Santa assignment
- ✅ Automatic tracking of assignment views
- 📋 Clear rules and guidelines display
- 🎨 Beautiful, responsive UI

### Assignment Algorithm
- 🎲 Random pairing with derangement algorithm
- ✨ Ensures no one gets themselves
- 🔒 Assignments kept confidential from admin
- 🔄 Can be regenerated at any time

## 🚀 Quick Start

### Prerequisites
- Python 3.13+ (or Python 3.10+)
- pip package manager

### Installation

1. **Clone or download the project**
```bash
cd gameApp
```

2. **Create and activate virtual environment**
```bash
python -m venv .venv

# On Windows
.venv\Scripts\activate

# On macOS/Linux
source .venv/bin/activate
```

3. **Install dependencies**
```bash
pip install fastapi uvicorn[standard] jinja2 python-multipart sqlalchemy bcrypt itsdangerous
```

4. **Run the application**
```bash
uvicorn main:app --reload
```

5. **Access the app**
Open your browser and navigate to: `http://127.0.0.1:8000`

## 🔐 Default Credentials

**Admin Account:**
- Username: `admin`
- Password: `admin123`

## 📖 Usage Guide

### For Admins

1. **Login** with admin credentials
2. **Add Users**
   - Enter username in the "Add New User" section
   - Click "Add User"
   - Copy the auto-generated password displayed
   - Share credentials with team members
3. **Generate Assignments**
   - Once all users are added, click "Generate Secret Santa Assignments"
   - This creates random pairings automatically
4. **Reset Passwords**
   - If a user forgets their password, find them in the Users Overview table
   - Click "🔑 Reset Password" button
   - Share the new password with the user

### For Players

1. **Login** with credentials provided by admin
2. **View Assignment**
   - Your Secret Santa recipient will be displayed
   - Read the rules and guidelines
3. **Logout** when done

## 🏗️ Project Structure

```
gameApp/
│
├── main.py                 # FastAPI application with all routes and logic
├── secret_santa.db         # SQLite database (auto-created)
├── templates/              # HTML templates
│   ├── login.html         # Login page
│   ├── admin.html         # Admin dashboard
│   └── dashboard.html     # Player dashboard
└── README.md              # This file
```

## 🗄️ Database Schema

### Users Table
- `id`: Primary key
- `username`: Unique username
- `password_hash`: Bcrypt hashed password
- `is_admin`: Boolean flag for admin role
- `has_viewed_assignment`: Tracks if user viewed their assignment

### Assignments Table
- `id`: Primary key
- `giver_id`: Foreign key to Users (who gives the gift)
- `receiver_id`: Foreign key to Users (who receives the gift)

## 🛠️ Technology Stack

- **Backend Framework:** FastAPI 0.124+
- **Database:** SQLite with SQLAlchemy 2.0
- **ORM:** SQLAlchemy with declarative models
- **Password Hashing:** bcrypt
- **Session Management:** Starlette SessionMiddleware
- **Templating:** Jinja2
- **Web Server:** Uvicorn

## 🎨 API Endpoints

### Public Routes
- `GET /` - Redirect to login or dashboard
- `GET /login` - Display login page
- `POST /login` - Process login
- `GET /logout` - Clear session and logout

### Player Routes
- `GET /dashboard` - Player dashboard with assignment

### Admin Routes
- `GET /admin` - Admin dashboard
- `POST /admin/add-user` - Create new user
- `POST /admin/generate-assignments` - Generate Secret Santa pairs
- `POST /admin/reset-password/{user_id}` - Reset user password

### API Documentation
- `GET /docs` - Interactive Swagger UI documentation
- `GET /redoc` - Alternative ReDoc documentation

## 🔧 Configuration

### Session Secret Key
The application auto-generates a secure random secret key for sessions. For production, set a fixed key in `main.py`:

```python
app.add_middleware(SessionMiddleware, secret_key="your-secure-secret-key-here")
```

### Database URL
By default, uses SQLite. To change database, modify in `main.py`:

```python
DATABASE_URL = "sqlite:///./secret_santa.db"
# For PostgreSQL: "postgresql://user:password@localhost/dbname"
# For MySQL: "mysql://user:password@localhost/dbname"
```

## 🎁 Secret Santa Rules

Default rules displayed to players:
- 💰 Budget: ₹200 (keep it reasonable and fun!)
- 🎟️ You can send an e-voucher or a physical gift
- 🎭 Add a fun dare to make it light-hearted and memorable
- 🤫 Keep your Secret Santa identity a secret until the reveal
- ✨ Be creative, thoughtful, and have fun with it!

## 🐛 Troubleshooting

### Module not found errors
Make sure all dependencies are installed:
```bash
pip install --upgrade fastapi uvicorn[standard] jinja2 python-multipart sqlalchemy bcrypt itsdangerous
```

### Database errors
Delete `secret_santa.db` and restart the app to recreate database:
```bash
rm secret_santa.db  # or del secret_santa.db on Windows
uvicorn main:app --reload
```

### Port already in use
Change the port number:
```bash
uvicorn main:app --reload --port 8001
```

### Python 3.13 compatibility
This app uses SQLAlchemy 2.0+ and Pydantic v2 for Python 3.13 compatibility.

## 📝 Development

### Run in development mode
```bash
uvicorn main:app --reload --log-level debug
```

### Run tests
```bash
pytest
```

## 🔒 Security Considerations

- ✅ Passwords are hashed with bcrypt
- ✅ Session-based authentication with secure cookies
- ✅ CSRF protection via POST requests
- ⚠️ For production: Use HTTPS
- ⚠️ For production: Set secure session cookie flags
- ⚠️ For production: Use environment variables for secrets

## 📄 License

This project is provided as-is for internal team use.

## 🤝 Contributing

This is an internal team project. For suggestions or improvements, contact the admin.

## 📧 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the API documentation at `/docs`
3. Contact your team admin

---

**Built with ❤️ for team fun and bonding!**

Enjoy your Secret Santa exchange! 🎅🎁
