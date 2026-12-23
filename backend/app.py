import os
from flask import Flask, has_app_context
from flask_cors import CORS
from application.config import Config
from flask_jwt_extended import JWTManager
from application.database import db
from flask_security import Security, SQLAlchemyUserDatastore, hash_password
from application.models import User, Role
from application.cache import cache
from celery import Celery
from celery.schedules import crontab
from dotenv import load_dotenv

load_dotenv()

app=Flask(__name__)
app.config.from_object(Config)
CORS(app)
db.init_app(app)
cache.init_app(app)
jwt = JWTManager(app)

app.config['CELERY_BROKER_URL'] = 'redis://localhost:6379/0'
app.config['CELERY_RESULT_BACKEND'] = 'redis://localhost:6379/0'
app.config['CELERY_IMPORTS'] = ['application.tasks']
app.config['CELERYBEAT_SCHEDULE'] = {
    'daily-reminder': {
        'task': 'application.tasks.daily_reminder_job', 
        'schedule': crontab(hour=18, minute=30),
    },
    'monthly-report': {
        'task': 'application.tasks.monthly_report_job',
        'schedule': crontab(0, 0, day_of_month='1'),                  
    },
}



def make_celery(app):
    celery = Celery(
        app.import_name,
        backend=app.config['CELERY_RESULT_BACKEND'],
        broker=app.config['CELERY_BROKER_URL']  
        
    )
    celery.conf.update(app.config)

    class ContextTask(celery.Task):
            def __call__(self, *args, **kwargs):
                if has_app_context(): 
                    return self.run(*args, **kwargs)
                with app.app_context():
                    return self.run(*args, **kwargs)

    celery.Task = ContextTask
    return celery

celery = make_celery(app)

user_datastore = SQLAlchemyUserDatastore(db, User, Role)
security = Security(app, user_datastore)


def create_admin_if_not_exist():
    admin = User.query.filter_by(roles_id=1).first()
    if not admin:
        hashed_password = hash_password(os.environ["ADMIN_PASSWORD"])
        email='admin@vehicleapptest.com'
        admin_role=Role(
            id=1,
            rolename='admin'
        )
        user_role=Role(
            id=0,
            rolename='user'
        )
        db.session.add(admin_role)
        db.session.add(user_role)
        db.session.commit()
        admin=User(
            username='admin',
            email=email,
            roles_id=1,
            full_name='Admin',
            password=hashed_password,
            address='Vehicle Parking App HQ',
            user_city='VPA City',
            pin_code='11111',
            fs_uniquifier=f"{email}_{os.urandom(8).hex()}"
        )
        db.session.add(admin)
        db.session.commit()
app.app_context().push()
from application.controllers import *


if __name__=='__main__':
    db.create_all()
    create_admin_if_not_exist()
    app.run(debug=True)
