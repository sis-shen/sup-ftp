import os
from datetime import timedelta

class Config:
    """应用配置类"""
    # 基础配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))

    # 数据库配置
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'mysql+pymysql://userfs:userfs@123@localhost:3306/file_system?charset=utf8mb4'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False
    SQLALCHEMY_POOL_SIZE = 20  # 连接池大小
    SQLALCHEMY_MAX_OVERFLOW = 10  # 超过连接池大小外最多创建的连接数

    # JWT配置
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key-change-in-production'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=7)

    # 文件上传配置
    MAX_CONTENT_LENGTH = 500 * 1024 * 1024  # 500MB
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'storage', 'users')
    TEMP_FOLDER = os.path.join(BASE_DIR, 'storage', 'temp')
    ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx',
                         'xls', 'xlsx', 'ppt', 'pptx', 'zip', 'rar', '7z', 'mp4',
                         'mp3', 'avi', 'mkv', 'py', 'java', 'cpp', 'c', 'js', 'html',
                         'css', 'json', 'xml', 'md', 'csv'}

    # 存储配置
    DEFAULT_USER_QUOTA = 10 * 1024 * 1024 * 1024  # 10GB
    TRASH_RETENTION_DAYS = 30
    TEMP_FILE_RETENTION_HOURS = 24

    # 日志配置
    LOG_FOLDER = os.path.join(BASE_DIR, 'logs')
    LOG_FILE = os.path.join(LOG_FOLDER, 'app.log')
    LOG_MAX_BYTES = 10 * 1024 * 1024  # 10MB
    LOG_BACKUP_COUNT = 10

    # CORS配置
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', 'http://localhost:8080').split(',')

    # 分页配置
    DEFAULT_PAGE_SIZE = 20
    MAX_PAGE_SIZE = 100

class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    SQLALCHEMY_ECHO = True

class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    SQLALCHEMY_ECHO = False

class TestingConfig(Config):
    """测试环境配置"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
