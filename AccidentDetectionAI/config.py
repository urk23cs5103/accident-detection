import os
from datetime import timedelta

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///accident_prediction.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Model settings
    MODEL_PATH = os.path.join('models')
    DEFAULT_MODEL = 'ensemble'
    
    # API settings
    API_RATE_LIMIT = '100/hour'
    
    # Cache settings
    CACHE_TYPE = 'simple'
    CACHE_DEFAULT_TIMEOUT = 300

class DevelopmentConfig(Config):
    DEBUG = True
    
class ProductionConfig(Config):
    DEBUG = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
