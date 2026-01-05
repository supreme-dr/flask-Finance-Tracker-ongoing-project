from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, FloatField, SubmitField, SelectField
from wtforms.validators import InputRequired, Length, Email, EqualTo, NumberRange

# -------------------
# Register Form
# -------------------
class RegisterForm(FlaskForm):
    username = StringField(
        "Username", validators=[InputRequired(), Length(min=2, max=150)]
    )
    email = StringField("Email", validators=[InputRequired(), Email()])
    password = PasswordField("Password", validators=[InputRequired(), Length(min=6)])
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[InputRequired(), EqualTo("password", message="Passwords must match")],
    )
    submit = SubmitField("Register")

# -------------------
# Login Form
# -------------------
class LoginForm(FlaskForm):
    email = StringField("Email", validators=[InputRequired(), Email()])
    password = PasswordField("Password", validators=[InputRequired()])
    submit = SubmitField("Login")

# -------------------
# Transaction Form
# -------------------
class TransactionForm(FlaskForm):
    title = StringField("Title", validators=[InputRequired(), Length(max=200)])
    amount = FloatField("Amount", validators=[InputRequired(), NumberRange(min=0.01)])
    type = SelectField(
        "Type",
        choices=[("income", "Income"), ("expense", "Expense")],
        validators=[InputRequired()],
    )
    submit = SubmitField("Add Transaction")
