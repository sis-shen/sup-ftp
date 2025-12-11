from datetime import datetime
from app import db

class User(db.Model):
    """用户模型"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    storage_quota = db.Column(db.BigInteger, default=10*1024*1024*1024)  # 10GB
    storage_used = db.Column(db.BigInteger, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    files = db.relationship('File', backref='owner', lazy='dynamic', cascade='all, delete-orphan')
    directories = db.relationship('Directory', backref='owner', lazy='dynamic', cascade='all, delete-orphan')
    audit_logs = db.relationship('AuditLog', backref='user', lazy='dynamic', cascade='all, delete-orphan')

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'username': self.username,
            'storage_quota': self.storage_quota,
            'storage_used': self.storage_used,
            'storage_available': self.storage_quota - self.storage_used,
            'storage_percent': round((self.storage_used / self.storage_quota) * 100, 2) if self.storage_quota > 0 else 0,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f'<User {self.username}>'
