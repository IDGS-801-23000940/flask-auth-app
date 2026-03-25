import os
import uuid
import pymysql
import logging
from logging.handlers import RotatingFileHandler

pymysql.install_as_MySQLdb()

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_security import Security, SQLAlchemyUserDatastore
from flask_security.utils import hash_password

# instancia BD
db = SQLAlchemy()

from .models import User, Role

user_datastore = SQLAlchemyUserDatastore(db, User, Role)


def create_app():

    app = Flask(__name__)

    app.config['SECRET_KEY'] = os.urandom(24)
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    app.config['SQLALCHEMY_DATABASE_URI'] = "mysql+pymysql://root:admin@127.0.0.1/flasksecurity"

    # configuración Flask-Security
    app.config['SECURITY_PASSWORD_HASH'] = "pbkdf2_sha512"
    app.config['SECURITY_PASSWORD_SALT'] = "thisissecretsalt"

    db.init_app(app)

    security = Security(app, user_datastore)

    # Configuración de Logging
    formatter = logging.Formatter('%(asctime)s - [%(levelname)s] - %(message)s')
    file_handler = RotatingFileHandler('app.log', maxBytes=100000, backupCount=3)
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)

    app.logger.info('Arranque de la aplicación')

    from werkzeug.exceptions import HTTPException

    @app.errorhandler(Exception)
    def handle_exception(e):
        if isinstance(e, HTTPException):
            app.logger.error(f"Error HTTP en la aplicación: {e}")
            return e
        
        app.logger.error(f"Error no controlado en la aplicación: {e}")
        return f"Ha ocurrido un error inesperado: {e}", 500

    with app.app_context():

        db.create_all()

        # roles
        user_datastore.find_or_create_role(name="admin", description="Administrator")
        user_datastore.find_or_create_role(name="end-user", description="End user")

        encrypted_password = hash_password("password")

        # usuarios de prueba
        if not user_datastore.find_user(email="juan@example.com"):
            user_datastore.create_user(
                name="Juan",
                email="juan@example.com",
                password=encrypted_password,
                fs_uniquifier=str(uuid.uuid4())
            )

        if not user_datastore.find_user(email="admin@example.com"):
            user_datastore.create_user(
                name="Admin",
                email="admin@example.com",
                password=encrypted_password,
                fs_uniquifier=str(uuid.uuid4())
            )

        db.session.commit()

    from .auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint)

    from .main import main as main_blueprint
    app.register_blueprint(main_blueprint)

    return app