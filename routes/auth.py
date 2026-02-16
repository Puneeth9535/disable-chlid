from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_user, logout_user, login_required, current_user
from models.user import User
from wtforms import Form, StringField, PasswordField, SelectField, validators
from wtforms.validators import DataRequired, Email, Length, EqualTo

auth_bp = Blueprint('auth', __name__)

class LoginForm(Form):
    email = StringField('Email', [DataRequired(), Email()])
    password = PasswordField('Password', [DataRequired()])

class RegisterForm(Form):
    name = StringField('Full Name', [DataRequired(), Length(min=2, max=50)])
    email = StringField('Email', [DataRequired(), Email()])
    password = PasswordField('Password', [
        DataRequired(),
        Length(min=6, message='Password must be at least 6 characters')
    ])
    confirm_password = PasswordField('Confirm Password', [
        DataRequired(),
        EqualTo('password', message='Passwords must match')
    ])
    role = SelectField('I am a', choices=[
        ('parent', 'Parent/Guardian'),
        ('therapist', 'Therapist/Educator')
    ])

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.main'))
    
    form = LoginForm(request.form)
    
    if request.method == 'POST' and form.validate():
        mongo = current_app.config['mongo']
        user, stored_password = User.get_by_email(mongo, form.email.data)
        
        if user and User.verify_password(stored_password, form.password.data):
            login_user(user)
            flash('Welcome back! 🎉', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard.main'))
        else:
            flash('Invalid email or password. Please try again.', 'error')
    
    return render_template('auth/login.html', form=form)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.main'))
    
    form = RegisterForm(request.form)
    
    if request.method == 'POST' and form.validate():
        mongo = current_app.config['mongo']
        
        # Check if email already exists
        existing_user, _ = User.get_by_email(mongo, form.email.data)
        if existing_user:
            flash('An account with this email already exists.', 'error')
            return render_template('auth/register.html', form=form)
        
        # Create new user
        try:
            user = User.create_user(
                mongo,
                name=form.name.data,
                email=form.email.data,
                password=form.password.data,
                role=form.role.data
            )
            login_user(user)
            flash('Account created successfully! Welcome to LifeSkills Buddy! 🌟', 'success')
            return redirect(url_for('dashboard.main'))
        except Exception as e:
            flash('An error occurred. Please try again.', 'error')
    
    return render_template('auth/register.html', form=form)

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out. See you soon! 👋', 'info')
    return redirect(url_for('index'))