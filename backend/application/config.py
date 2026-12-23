import os
from dotenv import load_dotenv

basedirectory=os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedirectory, '..', '.env'))

class Config():
    DEBUG = False
    SQLITE_DB_DIR = os.path.join(basedirectory, '../databases')
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(SQLITE_DB_DIR, "testdb.sqlite3")
    SECRET_KEY = os.environ["SECRET_KEY"]
    SQLALCHEMY_TRACK_MODIFICATIONS = False 
    SECURITY_PASSWORD_SALT = os.environ["SECURITY_PASSWORD_SALT"]
    WTF_CSRF_ENABLED=False
    JWT_SECRET_KEY = os.environ["JWT_SECRET_KEY"]
    CACHE_TYPE = "RedisCache"
    CACHE_REDIS_HOST = "localhost"
    CACHE_REDIS_PORT = 6379
    CACHE_REDIS_DB = 0
    CACHE_DEFAULT_TIMEOUT = 300