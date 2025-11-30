import os

basedirectory=os.path.abspath(os.path.dirname(__file__))

class Config():
    DEBUG = False
    SQLITE_DB_DIR = os.path.join(basedirectory, '../databases')
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(SQLITE_DB_DIR, "testdb.sqlite3")
    SECRET_KEY = 'secret_key_vhpaiitmmadiiprjct'
    SQLALCHEMY_TRACK_MODIFICATIONS = False 
    SECURITY_PASSWORD_SALT= "secretkeyforproject" 
    WTF_CSRF_ENABLED=False
    SECURITY_TOKEN_AUTHENTICATINO_HEADER="Authorization"
    JWT_SECRET_KEY="jwtsecretkeyforproject"
    CACHE_TYPE = "RedisCache"
    CACHE_REDIS_HOST = "localhost"
    CACHE_REDIS_PORT = 6379
    CACHE_REDIS_DB = 0
    CACHE_DEFAULT_TIMEOUT = 300