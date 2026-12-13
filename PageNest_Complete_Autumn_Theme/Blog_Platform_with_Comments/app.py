import os
from datetime import datetime
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, abort
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "change-this-secret-key-before-deployment")

# MySQL is used when DATABASE_URL is provided. SQLite makes the project easy to run locally.
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///blog_platform.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message_category = "info"


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(60), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)
    posts = db.relationship("Post", backref="author", lazy=True, cascade="all, delete-orphan")
    comments = db.relationship("Comment", backref="author", lazy=True, cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    comments = db.relationship("Comment", backref="post", lazy=True, cascade="all, delete-orphan")


class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(1000), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey("post.id"), nullable=False)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@app.context_processor
def inject_counts():
    if current_user.is_authenticated:
        return {"my_post_count": Post.query.filter_by(user_id=current_user.id).count()}
    return {"my_post_count": 0}


@app.route("/")
def index():
    posts = Post.query.order_by(Post.created_at.desc()).all()
    total_posts = Post.query.count()
    total_comments = Comment.query.count()
    total_users = User.query.count()
    my_posts_total = Post.query.filter_by(user_id=current_user.id).count() if current_user.is_authenticated else 0
    return render_template(
        "index.html",
        posts=posts,
        total_posts=total_posts,
        total_comments=total_comments,
        total_users=total_users,
        my_posts_total=my_posts_total,
    )


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if len(username) < 3:
            flash("Username must contain at least 3 characters.", "error")
        elif "@" not in email:
            flash("Please enter a valid email address.", "error")
        elif len(password) < 6:
            flash("Password must contain at least 6 characters.", "error")
        elif User.query.filter((User.username == username) | (User.email == email)).first():
            flash("That username or email is already registered.", "error")
        else:
            user = User(username=username, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash("Your account has been created. Welcome!", "success")
            return redirect(url_for("index"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    if request.method == "POST":
        identity = request.form.get("identity", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter((User.email == identity.lower()) | (User.username == identity)).first()
        if user and user.check_password(password):
            login_user(user)
            flash("You are now logged in.", "success")
            return redirect(request.args.get("next") or url_for("index"))
        flash("Incorrect username/email or password.", "error")
    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "success")
    return redirect(url_for("index"))


@app.route("/post/new", methods=["GET", "POST"])
@login_required
def new_post():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        if not title or not content:
            flash("Please fill in both the title and content.", "error")
        elif len(title) > 180:
            flash("The title must be 180 characters or fewer.", "error")
        else:
            post = Post(title=title, content=content, user_id=current_user.id)
            db.session.add(post)
            db.session.commit()
            flash("Your blog post has been published.", "success")
            return redirect(url_for("view_post", post_id=post.id))
    return render_template("post_form.html", post=None)


@app.route("/post/<int:post_id>")
def view_post(post_id):
    post = Post.query.get_or_404(post_id)
    return render_template("post_detail.html", post=post)


@app.route("/post/<int:post_id>/edit", methods=["GET", "POST"])
@login_required
def edit_post(post_id):
    post = Post.query.get_or_404(post_id)
    if post.user_id != current_user.id:
        abort(403)
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        if not title or not content:
            flash("Please fill in both fields.", "error")
        elif len(title) > 180:
            flash("The title must be 180 characters or fewer.", "error")
        else:
            post.title, post.content = title, content
            db.session.commit()
            flash("Your changes have been saved.", "success")
            return redirect(url_for("view_post", post_id=post.id))
    return render_template("post_form.html", post=post)


@app.route("/post/<int:post_id>/delete", methods=["POST"])
@login_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    if post.user_id != current_user.id:
        abort(403)
    db.session.delete(post)
    db.session.commit()
    flash("The post was deleted.", "success")
    return redirect(url_for("my_posts"))


@app.route("/post/<int:post_id>/comment", methods=["POST"])
@login_required
def add_comment(post_id):
    post = Post.query.get_or_404(post_id)
    content = request.form.get("content", "").strip()
    if not content:
        flash("A comment cannot be empty.", "error")
    elif len(content) > 1000:
        flash("Comments must be 1000 characters or fewer.", "error")
    else:
        db.session.add(Comment(content=content, user_id=current_user.id, post_id=post.id))
        db.session.commit()
        flash("Your comment has been added.", "success")
    return redirect(url_for("view_post", post_id=post.id) + "#comments")


@app.route("/comment/<int:comment_id>/delete", methods=["POST"])
@login_required
def delete_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    if comment.user_id != current_user.id:
        abort(403)
    post_id = comment.post_id
    db.session.delete(comment)
    db.session.commit()
    flash("Your comment was deleted.", "success")
    return redirect(url_for("view_post", post_id=post_id) + "#comments")


@app.route("/my-posts")
@login_required
def my_posts():
    posts = Post.query.filter_by(user_id=current_user.id).order_by(Post.created_at.desc()).all()
    return render_template("my_posts.html", posts=posts)


@app.route("/my-comments")
@login_required
def my_comments():
    comments = Comment.query.filter_by(user_id=current_user.id).order_by(Comment.created_at.desc()).all()
    return render_template("my_comments.html", comments=comments)


# Simple REST API endpoints for frontend/integration practice.
@app.route("/api/posts", methods=["GET", "POST"])
def api_posts():
    if request.method == "GET":
        posts = Post.query.order_by(Post.created_at.desc()).all()
        return jsonify([post_to_dict(post) for post in posts])
    if not current_user.is_authenticated:
        return jsonify({"error": "Login required"}), 401
    data = request.get_json(silent=True) or {}
    title, content = str(data.get("title", "")).strip(), str(data.get("content", "")).strip()
    if not title or not content:
        return jsonify({"error": "title and content are required"}), 400
    post = Post(title=title[:180], content=content, user_id=current_user.id)
    db.session.add(post)
    db.session.commit()
    return jsonify(post_to_dict(post)), 201


@app.route("/api/posts/<int:post_id>", methods=["GET", "PUT", "DELETE"])
def api_post_detail(post_id):
    post = Post.query.get_or_404(post_id)
    if request.method == "GET":
        result = post_to_dict(post)
        result["comments"] = [comment_to_dict(c) for c in post.comments]
        return jsonify(result)
    if not current_user.is_authenticated:
        return jsonify({"error": "Login required"}), 401
    if post.user_id != current_user.id:
        return jsonify({"error": "You can only change your own posts"}), 403
    if request.method == "DELETE":
        db.session.delete(post)
        db.session.commit()
        return jsonify({"message": "Post deleted"})
    data = request.get_json(silent=True) or {}
    title, content = str(data.get("title", post.title)).strip(), str(data.get("content", post.content)).strip()
    if not title or not content:
        return jsonify({"error": "title and content cannot be empty"}), 400
    post.title, post.content = title[:180], content
    db.session.commit()
    return jsonify(post_to_dict(post))


@app.route("/api/posts/<int:post_id>/comments", methods=["GET", "POST"])
def api_comments(post_id):
    post = Post.query.get_or_404(post_id)
    if request.method == "GET":
        return jsonify([comment_to_dict(c) for c in post.comments])
    if not current_user.is_authenticated:
        return jsonify({"error": "Login required"}), 401
    data = request.get_json(silent=True) or {}
    content = str(data.get("content", "")).strip()
    if not content:
        return jsonify({"error": "content is required"}), 400
    comment = Comment(content=content[:1000], user_id=current_user.id, post_id=post.id)
    db.session.add(comment)
    db.session.commit()
    return jsonify(comment_to_dict(comment)), 201


def post_to_dict(post):
    return {"id": post.id, "title": post.title, "content": post.content,
            "author": post.author.username, "created_at": post.created_at.isoformat(),
            "comment_count": len(post.comments)}


def comment_to_dict(comment):
    return {"id": comment.id, "content": comment.content,
            "author": comment.author.username, "post_id": comment.post_id,
            "created_at": comment.created_at.isoformat()}


@app.errorhandler(403)
def forbidden(_error):
    return render_template("error.html", code=403, message="You do not have permission to do that."), 403


@app.errorhandler(404)
def not_found(_error):
    return render_template("error.html", code=404, message="The page or post could not be found."), 404


with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(debug=True)
