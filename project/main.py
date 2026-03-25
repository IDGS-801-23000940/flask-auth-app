from flask import Blueprint, render_template
from flask_security import login_required, current_user
from flask_security.decorators import roles_required

main = Blueprint('main', __name__)

# Ruta principal
@main.route('/')
def index():
    return render_template('index.html')

# Perfil de usuario
@main.route('/profile')
@login_required
def profile():
    return render_template('profile.html', name=current_user.name)