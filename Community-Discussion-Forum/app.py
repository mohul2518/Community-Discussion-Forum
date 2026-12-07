
import os
from datetime import datetime

from flask import (
    Flask, render_template, request, redirect,
    url_for, flash
)
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager, UserMixin, login_user,
    login_required, logout_user, current_user
)
from flask_socketio import SocketIO, emit, join_room
from werkzeug.security import generate_password_hash, check_password_hash


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

app = Flask(__name__)

os.makedirs(app.instance_path, exist_ok=True)

app.config["SECRET_KEY"] = "community-forum-dev-secret-change-later"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///forum.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"

socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")


# --------------------------------------------------
# DATABASE MODELS
# --------------------------------------------------

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="MEMBER")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(80), default="General")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    author = db.relationship("User", backref="posts")

    comments = db.relationship(
        "Comment", backref="post", cascade="all, delete-orphan"
    )
    votes = db.relationship(
        "Vote", backref="post", cascade="all, delete-orphan"
    )

    @property
    def score(self):
        return sum(v.value for v in self.votes)


class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    post_id = db.Column(db.Integer, db.ForeignKey("post.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    author = db.relationship("User", backref="comments")


class Vote(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    value = db.Column(db.Integer, nullable=False)

    post_id = db.Column(db.Integer, db.ForeignKey("post.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    __table_args__ = (
        db.UniqueConstraint("post_id", "user_id", name="unique_user_post_vote"),
    )


class ChatMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    text = db.Column(db.String(2000), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# --------------------------------------------------
# USER LOGIN MANAGEMENT
# --------------------------------------------------

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.route("/")
def index():
    posts = Post.query.order_by(Post.created_at.desc()).all()
    return render_template("index.html", posts=posts)


# --------------------------------------------------
# USER REGISTRATION
# --------------------------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("Please fill in all fields.", "error")
            return redirect(url_for("register"))

        if len(password) < 6:
            flash("Password must contain at least 6 characters.", "error")
            return redirect(url_for("register"))

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash("Email already registered.", "error")
            return redirect(url_for("register"))

        new_user = User(
            name=name,
            email=email,
            password=generate_password_hash(password)
        )

        db.session.add(new_user)
        db.session.commit()

        login_user(new_user)

        flash("Account created successfully!", "success")
        return redirect(url_for("index"))

    return render_template("register.html")


# --------------------------------------------------
# USER LOGIN
# --------------------------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            flash("Welcome back!", "success")
            return redirect(url_for("index"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


# --------------------------------------------------
# USER LOGOUT
# --------------------------------------------------

@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "success")
    return redirect(url_for("index"))


# --------------------------------------------------
# CREATE DISCUSSION POST
# --------------------------------------------------

@app.route("/create-post", methods=["POST"])
@login_required
def create_post():

    title = request.form.get("title", "").strip()
    content = request.form.get("content", "").strip()
    category = request.form.get("category", "General").strip()

    if not title or not content:
        flash("Title and content are required.", "error")
        return redirect(url_for("index"))

    new_post = Post(
        title=title,
        content=content,
        category=category or "General",
        user_id=current_user.id
    )

    db.session.add(new_post)
    db.session.commit()

    flash("Discussion created successfully!", "success")
    return redirect(url_for("index"))


# --------------------------------------------------
# VIEW POST AND ADD COMMENTS
# --------------------------------------------------

@app.route("/post/<int:post_id>", methods=["GET", "POST"])
def post_detail(post_id):

    post = db.get_or_404(Post, post_id)

    if request.method == "POST":

        if not current_user.is_authenticated:
            flash("Please log in to comment.", "error")
            return redirect(url_for("login"))

        content = request.form.get("content", "").strip()

        if content:
            comment = Comment(
                content=content,
                post_id=post.id,
                user_id=current_user.id
            )

            db.session.add(comment)
            db.session.commit()

            flash("Comment added!", "success")

        return redirect(url_for("post_detail", post_id=post.id))

    comments = Comment.query.filter_by(post_id=post.id).order_by(
        Comment.created_at.asc()
    ).all()

    return render_template(
        "post.html",
        post=post,
        comments=comments
    )


# --------------------------------------------------
# UPVOTE AND DOWNVOTE
# --------------------------------------------------

@app.route("/vote/<int:post_id>/<int:value>", methods=["POST"])
@login_required
def vote(post_id, value):

    if value not in (-1, 1):
        flash("Invalid vote.", "error")
        return redirect(url_for("index"))

    post = db.get_or_404(Post, post_id)

    existing_vote = Vote.query.filter_by(
        post_id=post.id,
        user_id=current_user.id
    ).first()

    if existing_vote:

        if existing_vote.value == value:
            db.session.delete(existing_vote)
        else:
            existing_vote.value = value

    else:
        new_vote = Vote(
            post_id=post.id,
            user_id=current_user.id,
            value=value
        )
        db.session.add(new_vote)

    db.session.commit()

    return redirect(url_for("post_detail", post_id=post.id))


# --------------------------------------------------
# CHAT PAGE
# --------------------------------------------------

@app.route("/chat")
@login_required
def chat():

    messages = ChatMessage.query.order_by(
        ChatMessage.created_at.desc()
    ).limit(100).all()

    messages.reverse()

    return render_template("chat.html", messages=messages)


# --------------------------------------------------
# REAL-TIME CHAT USING SOCKET.IO
# --------------------------------------------------

@socketio.on("connect")
def handle_connect(auth=None):

    if not current_user.is_authenticated:
        return False


@socketio.on("room:join")
def handle_join():

    if not current_user.is_authenticated:
        return

    join_room("general")


@socketio.on("message:send")
def handle_message(data):

    if not current_user.is_authenticated:
        return

    if not isinstance(data, dict):
        return

    text = str(data.get("text", "")).strip()

    if not text or len(text) > 2000:
        return

    message = ChatMessage(
        username=current_user.name,
        text=text
    )

    db.session.add(message)
    db.session.commit()

    emit(
        "message:new",
        {
            "username": message.username,
            "text": message.text,
            "time": message.created_at.strftime("%H:%M")
        },
        room="general"
    )


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

with app.app_context():
    db.create_all()
    print("Database tables created successfully!")


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":
    print("=" * 50)
    print("COMMUNITY DISCUSSION FORUM")
    print("=" * 50)
    print("Server running at http://127.0.0.1:5000")

    socketio.run(
        app,
        host="127.0.0.1",
        port=5000,
        debug=True,
        allow_unsafe_werkzeug=True
    )
