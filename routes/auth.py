from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from flask_wtf import FlaskForm
from wtforms import PasswordField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length

from extensions import db, limiter
from models.contractor import Contractor

auth = Blueprint('auth', __name__, url_prefix='/auth')

LANGUAGE_CHOICES = [
    ('english', 'English'),
    ('telugu', 'Telugu'),
    ('hindi', 'Hindi'),
]


class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Sign In')


class RegisterForm(FlaskForm):
    name = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    company_name = StringField('Company Name', validators=[DataRequired(), Length(min=2, max=200)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    phone = StringField('Phone', validators=[DataRequired(), Length(min=10, max=20)])
    language = SelectField(
        'Language',
        choices=LANGUAGE_CHOICES,
        validators=[DataRequired()],
        default='english',
    )
    password = PasswordField('Password', validators=[DataRequired(), Length(min=8)])
    confirm_password = PasswordField(
        'Confirm Password',
        validators=[DataRequired(), EqualTo('password', message='Passwords must match.')],
    )
    submit = SubmitField('Create Account')


@auth.route('/register', methods=['GET', 'POST'])
@limiter.limit('5 per minute')
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    form = RegisterForm()
    if form.validate_on_submit():
        email = form.email.data.lower().strip()
        if Contractor.query.filter_by(email=email).first():
            flash('An account with that email already exists.', 'danger')
        else:
            contractor = Contractor(
                name=form.name.data.strip(),
                company_name=form.company_name.data.strip(),
                email=email,
                phone=form.phone.data.strip(),
                language=form.language.data,
                password_hash='',
            )
            contractor.set_password(form.password.data)
            db.session.add(contractor)
            db.session.commit()
            login_user(contractor, remember=False)
            flash('Welcome to HeatGuard! Your account has been created.', 'success')
            return redirect(url_for('dashboard.index'))

    return render_template('auth/register.html', form=form)


@auth.route('/login', methods=['GET', 'POST'])
@limiter.limit('10 per minute')
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    form = LoginForm()
    if form.validate_on_submit():
        contractor = Contractor.query.filter_by(email=form.email.data.lower().strip()).first()
        if contractor and contractor.check_password(form.password.data):
            login_user(contractor, remember=False)
            flash('Signed in successfully.', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard.index'))
        flash('Invalid email or password.', 'danger')

    return render_template('auth/login.html', form=form)


@auth.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been signed out.', 'info')
    return redirect(url_for('auth.login'))
