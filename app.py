import os
from flask import Flask, render_template, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required,
    current_user,
    UserMixin,
)
from werkzeug.security import generate_password_hash, check_password_hash
from forms import RegisterForm, LoginForm, TransactionForm

# -------------------
# Flask App
# -------------------
app = Flask(__name__, instance_relative_config=True)

os.makedirs(app.instance_path, exist_ok=True)

app.config["SECRET_KEY"] = "super-secret-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(app.instance_path, "finance.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# -------------------
# Database
# -------------------
db = SQLAlchemy(app)

# -------------------
# Login Manager
# -------------------
login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.init_app(app)

# -------------------
# Models
# -------------------
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    transactions = db.relationship("Transaction", backref="owner", lazy=True)

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    type = db.Column(db.String(50), nullable=False)  # income or expense
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

# -------------------
# Load User
# -------------------
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# -------------------
# Initialize DB
# -------------------
with app.app_context():
    db.create_all()

# -------------------
# Routes
# -------------------
@app.route("/")
def home():
    return redirect(url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash("Email already exists.", "danger")
            return render_template("register.html", form=form)

        user = User(
            username=form.username.data,
            email=form.email.data,
            password=generate_password_hash(form.password.data),
        )
        db.session.add(user)
        db.session.commit()
        flash("Account created. Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html", form=form)

@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            return redirect(url_for("dashboard"))
        flash("Invalid login details", "danger")

    return render_template("login.html", form=form)

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))

# -------------------
# Dashboard
# -------------------
@app.route("/dashboard")
@login_required
def dashboard():
    form = TransactionForm()
    transactions = Transaction.query.filter_by(
        user_id=current_user.id
    ).order_by(Transaction.id.desc()).all()

    total_income = sum(t.amount for t in transactions if t.type == "income")
    total_expense = sum(t.amount for t in transactions if t.type == "expense")
    balance = total_income - total_expense

    return render_template(
        "dashboard.html",
        form=form,
        transactions=transactions,
        total_income=total_income,
        total_expense=total_expense,
        balance=balance
    )

# -------------------
# Add Transaction (AJAX-ready)
# -------------------
@app.route("/add_transaction", methods=["POST"])
@login_required
def add_transaction():
    form = TransactionForm()
    if form.validate_on_submit():
        transaction = Transaction(
            title=form.title.data,
            amount=form.amount.data,
            type=form.type.data,
            user_id=current_user.id
        )
        db.session.add(transaction)
        db.session.commit()
        return render_template("transaction_item.html", transaction=transaction)

    return jsonify({"error": "Invalid data"}), 400

# -------------------
# Run App
# -------------------
if __name__ == "__main__":
    app.run(debug=True)
