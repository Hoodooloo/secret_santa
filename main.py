# Secret Santa with a Dare Web App
# To run this app:
# 1. Install dependencies: pip install fastapi uvicorn jinja2 python-multipart sqlalchemy bcrypt
# 2. Run the app: uvicorn main:app --reload
# 3. Open http://127.0.0.1:8000 in your browser
# 4. Default admin credentials: username=admin, password=admin123

from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy import create_engine, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker, Session
import bcrypt
import secrets
import string
import random

# Database setup
DATABASE_URL = "sqlite:///./secret_santa.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for SQLAlchemy 2.0 style
class Base(DeclarativeBase):
    pass

# Models
class User(Base):
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String, nullable=False)
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)
    has_viewed_assignment: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Relationships
    giving_to: Mapped[list["Assignment"]] = relationship(
        "Assignment", foreign_keys="Assignment.giver_id", back_populates="giver"
    )
    receiving_from: Mapped[list["Assignment"]] = relationship(
        "Assignment", foreign_keys="Assignment.receiver_id", back_populates="receiver"
    )

class Assignment(Base):
    __tablename__ = "assignments"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    giver_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    receiver_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Relationships
    giver: Mapped["User"] = relationship("User", foreign_keys=[giver_id], back_populates="giving_to")
    receiver: Mapped["User"] = relationship("User", foreign_keys=[receiver_id], back_populates="receiving_from")

# Create tables
Base.metadata.create_all(bind=engine)

# FastAPI app setup with metadata for Swagger UI
app = FastAPI(
    title="🎅 Secret Santa with a Dare",
    description="""
    A fun and simple web application for organizing Secret Santa gift exchanges with your team.
    
    ## Features
    
    * **User Authentication** - Secure login with bcrypt hashing
    * **Admin Dashboard** - Manage users and generate assignments
    * **Player Dashboard** - View your Secret Santa assignment
    * **Password Reset** - Admins can reset forgotten passwords
    * **Assignment Generation** - Random pairing with derangement algorithm
    
    ## Default Admin Credentials
    
    * Username: `admin`
    * Password: `admin123`
    
    ## How It Works
    
    1. Admin logs in and adds team members
    2. Admin generates Secret Santa assignments
    3. Team members log in to see who they're gifting
    4. Everyone has fun with gifts and dares! 🎁
    """,
    version="1.0.0",
    contact={
        "name": "Internal Team Project",
    },
    license_info={
        "name": "Internal Use",
    },
    docs_url="/docs",
    redoc_url="/redoc",
)
app.add_middleware(SessionMiddleware, secret_key=secrets.token_hex(32))

templates = Jinja2Templates(directory="templates")

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Helper functions
def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    """Verify a password against its hash"""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def generate_random_password(length: int = 8) -> str:
    """Generate a random alphanumeric password"""
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))

def get_current_user(request: Request, db: Session = Depends(get_db)):
    """Get the currently logged-in user from session"""
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    return db.query(User).filter(User.id == user_id).first()

# Initialize admin user on startup
@app.on_event("startup")
def create_admin_user():
    """Create default admin user if none exists"""
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.is_admin == True).first()
        if not admin:
            admin_user = User(
                username="admin",
                password_hash=hash_password("admin123"),
                is_admin=True
            )
            db.add(admin_user)
            db.commit()
            print("Admin user created: username=admin, password=admin123")
    finally:
        db.close()

# Routes
@app.get(
    "/",
    response_class=HTMLResponse,
    tags=["Public"],
    summary="Home Page",
    description="Redirects to login page if not authenticated, otherwise redirects to dashboard."
)
async def root(request: Request):
    """Redirect to login or dashboard based on auth status"""
    if request.session.get("user_id"):
        return RedirectResponse(url="/dashboard", status_code=303)
    return RedirectResponse(url="/login", status_code=303)

@app.get(
    "/login",
    response_class=HTMLResponse,
    tags=["Authentication"],
    summary="Login Page",
    description="Displays the login form. If user is already authenticated, redirects to dashboard."
)
async def login_page(request: Request, error: str = None):
    """Show login page"""
    # If already logged in, redirect to dashboard
    if request.session.get("user_id"):
        return RedirectResponse(url="/dashboard", status_code=303)
    return templates.TemplateResponse("login.html", {"request": request, "error": error})

@app.post(
    "/login",
    tags=["Authentication"],
    summary="Process Login",
    description="Validates user credentials and creates a session. Redirects admin users to /admin and regular users to /dashboard."
)
async def login(request: Request, username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    """Handle login form submission"""
    user = db.query(User).filter(User.username == username).first()
    
    if user and verify_password(password, user.password_hash):
        request.session["user_id"] = user.id
        
        # Redirect admin to admin page, others to dashboard
        if user.is_admin:
            return RedirectResponse(url="/admin", status_code=303)
        else:
            return RedirectResponse(url="/dashboard", status_code=303)
    else:
        return RedirectResponse(url="/login?error=Invalid username or password", status_code=303)

@app.get(
    "/logout",
    tags=["Authentication"],
    summary="Logout",
    description="Clears the user session and redirects to the login page."
)
async def logout(request: Request):
    """Clear session and redirect to login"""
    request.session.clear()
    return RedirectResponse(url="/login", status_code=303)

@app.get(
    "/dashboard",
    response_class=HTMLResponse,
    tags=["Player"],
    summary="Player Dashboard",
    description="Displays the player's Secret Santa assignment. Automatically marks assignment as viewed. Requires authentication."
)
async def dashboard(request: Request, db: Session = Depends(get_db)):
    """Player dashboard showing their Secret Santa assignment"""
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse(url="/login", status_code=303)
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        request.session.clear()
        return RedirectResponse(url="/login", status_code=303)
    
    # Admin should go to admin page
    if user.is_admin:
        return RedirectResponse(url="/admin", status_code=303)
    
    # Get user's assignment
    assignment = db.query(Assignment).filter(Assignment.giver_id == user.id).first()
    
    recipient_name = None
    if assignment:
        recipient = db.query(User).filter(User.id == assignment.receiver_id).first()
        if recipient:
            recipient_name = recipient.username
            
            # Mark that user has viewed their assignment
            if not user.has_viewed_assignment:
                user.has_viewed_assignment = True
                db.commit()
    
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "username": user.username,
        "recipient_name": recipient_name
    })

@app.get(
    "/admin",
    response_class=HTMLResponse,
    tags=["Admin"],
    summary="Admin Dashboard",
    description="Admin control panel showing user statistics, user management, and assignment generation. Requires admin authentication."
)
async def admin_page(
    request: Request, 
    new_user: str = None, 
    new_password: str = None,
    reset_user: str = None,
    reset_password: str = None,
    db: Session = Depends(get_db)
):
    """Admin page for managing users and generating assignments"""
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse(url="/login", status_code=303)
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_admin:
        return RedirectResponse(url="/dashboard", status_code=303)
    
    # Get statistics
    total_users = db.query(User).filter(User.is_admin == False).count()
    viewed_count = db.query(User).filter(User.is_admin == False, User.has_viewed_assignment == True).count()
    not_viewed_count = total_users - viewed_count
    
    # Get all non-admin users for display
    users = db.query(User).filter(User.is_admin == False).all()
    
    return templates.TemplateResponse("admin.html", {
        "request": request,
        "total_users": total_users,
        "viewed_count": viewed_count,
        "not_viewed_count": not_viewed_count,
        "users": users,
        "new_user": new_user,
        "new_password": new_password,
        "reset_user": reset_user,
        "reset_password": reset_password
    })

@app.post(
    "/admin/add-user",
    tags=["Admin"],
    summary="Add New User",
    description="Creates a new user with a randomly generated 8-character alphanumeric password. Returns to admin page displaying the credentials. Requires admin authentication."
)
async def add_user(request: Request, username: str = Form(...), db: Session = Depends(get_db)):
    """Add a new user with a randomly generated password"""
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse(url="/login", status_code=303)
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_admin:
        return RedirectResponse(url="/dashboard", status_code=303)
    
    # Check if username already exists
    existing = db.query(User).filter(User.username == username).first()
    if existing:
        return RedirectResponse(url="/admin?error=Username already exists", status_code=303)
    
    # Generate random password
    random_password = generate_random_password()
    
    # Create new user
    new_user = User(
        username=username,
        password_hash=hash_password(random_password),
        is_admin=False,
        has_viewed_assignment=False
    )
    db.add(new_user)
    db.commit()
    
    # Redirect back to admin page with new credentials displayed
    return RedirectResponse(url=f"/admin?new_user={username}&new_password={random_password}", status_code=303)

@app.post(
    "/admin/generate-assignments",
    tags=["Admin"],
    summary="Generate Secret Santa Assignments",
    description="Creates random Secret Santa pairings using derangement algorithm (ensures no one gets themselves). Overwrites existing assignments and resets view status. Requires admin authentication."
)
async def generate_assignments(request: Request, db: Session = Depends(get_db)):
    """Generate Secret Santa assignments for all non-admin users"""
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse(url="/login", status_code=303)
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_admin:
        return RedirectResponse(url="/dashboard", status_code=303)
    
    # Get all non-admin users
    users = db.query(User).filter(User.is_admin == False).all()
    
    if len(users) < 2:
        return RedirectResponse(url="/admin?error=Need at least 2 users to generate assignments", status_code=303)
    
    # Delete existing assignments
    db.query(Assignment).delete()
    
    # Reset has_viewed_assignment for all users
    for u in users:
        u.has_viewed_assignment = False
    
    # Create random assignment using derangement (no one gets themselves)
    givers = users.copy()
    receivers = users.copy()
    
    # Shuffle receivers until we get a valid derangement
    valid = False
    max_attempts = 1000
    attempts = 0
    
    while not valid and attempts < max_attempts:
        random.shuffle(receivers)
        valid = all(givers[i].id != receivers[i].id for i in range(len(givers)))
        attempts += 1
    
    if not valid:
        return RedirectResponse(url="/admin?error=Failed to generate valid assignments", status_code=303)
    
    # Create assignments
    for giver, receiver in zip(givers, receivers):
        assignment = Assignment(giver_id=giver.id, receiver_id=receiver.id)
        db.add(assignment)
    
    db.commit()
    
    return RedirectResponse(url="/admin?success=Assignments generated successfully", status_code=303)

@app.post(
    "/admin/reset-password/{user_id}",
    tags=["Admin"],
    summary="Reset User Password",
    description="Generates a new random password for the specified user. Returns to admin page displaying the new credentials. Requires admin authentication."
)
async def reset_password(request: Request, user_id: int, db: Session = Depends(get_db)):
    """Reset a user's password and display the new password to admin"""
    admin_id = request.session.get("user_id")
    if not admin_id:
        return RedirectResponse(url="/login", status_code=303)
    
    admin = db.query(User).filter(User.id == admin_id).first()
    if not admin or not admin.is_admin:
        return RedirectResponse(url="/dashboard", status_code=303)
    
    # Get the user to reset
    user = db.query(User).filter(User.id == user_id).first()
    if not user or user.is_admin:
        return RedirectResponse(url="/admin?error=User not found", status_code=303)
    
    # Generate new password
    new_password = generate_random_password()
    
    # Update user's password
    user.password_hash = hash_password(new_password)
    db.commit()
    
    # Redirect back with new credentials
    return RedirectResponse(url=f"/admin?reset_user={user.username}&reset_password={new_password}", status_code=303)

@app.post(
    "/admin/delete-user/{user_id}",
    tags=["Admin"],
    summary="Delete User",
    description="Deletes a user and all their assignments. Cannot delete admin users. Requires admin authentication."
)
async def delete_user(request: Request, user_id: int, db: Session = Depends(get_db)):
    """Delete a user from the system"""
    admin_id = request.session.get("user_id")
    if not admin_id:
        return RedirectResponse(url="/login", status_code=303)
    
    admin = db.query(User).filter(User.id == admin_id).first()
    if not admin or not admin.is_admin:
        return RedirectResponse(url="/dashboard", status_code=303)
    
    # Get the user to delete
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return RedirectResponse(url="/admin?error=User not found", status_code=303)
    
    if user.is_admin:
        return RedirectResponse(url="/admin?error=Cannot delete admin users", status_code=303)
    
    # Delete user's assignments (both as giver and receiver)
    db.query(Assignment).filter(
        (Assignment.giver_id == user_id) | (Assignment.receiver_id == user_id)
    ).delete()
    
    # Delete the user
    db.delete(user)
    db.commit()
    
    return RedirectResponse(url="/admin?success=User deleted successfully", status_code=303)
