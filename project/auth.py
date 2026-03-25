import uuid

from flask import Blueprint, render_template, url_for, request, flash, redirect, current_app
from flask_security.utils import login_user, logout_user, hash_password, verify_password

from .models import User
from . import db, user_datastore

auth = Blueprint('auth', __name__, url_prefix='/security')


@auth.route('/login')
def login():
    return render_template('security/login.html')


@auth.route('/login', methods=['POST'])
def login_post():

    email = request.form.get('email')
    password = request.form.get('password')
    remember = True if request.form.get('remember') else False

    user = User.query.filter_by(email=email).first()

    if not user or not verify_password(password, user.password):
        current_app.logger.warning(f"Intento de acceso fallido (Login incorrecto). Email introducido: {email}")
        flash('El usuario o contraseña son incorrectos')
        return redirect(url_for('auth.login'))

    login_user(user, remember=remember)
    current_app.logger.info(f"Acceso de usuario (Login exitoso): {user.email}")

    return redirect(url_for('main.profile'))


@auth.route('/register')
def register():
    return render_template('security/register.html')


@auth.route('/register', methods=['POST'])
def register_post():

    email = request.form.get('email')
    name = request.form.get('name')
    password = request.form.get('password')

    user = User.query.filter_by(email=email).first()

    if user:
        flash('Ya existe un usuario con ese email')
        return redirect(url_for('auth.register'))

    user_datastore.create_user(
        name=name,
        email=email,
        password=hash_password(password),
        fs_uniquifier=str(uuid.uuid4())
    )

    db.session.commit()
    
    current_app.logger.info(f"Registro de nuevo usuario completado. Email: {email}, Nombre: {name}")

    return redirect(url_for('auth.login'))


@auth.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('main.index'))