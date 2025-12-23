from datetime import datetime
from app import db

class File(db.Model):
    """文件模型"""
    __tablename__ = 'files'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    filename = db.Column(db.String(255), nullable=False)  # 原始文件名
    stored_name = db.Column(db.String(255), nullable=False)  # UUID存储名
    file_path = db.Column(db.String(500))  # 用户目录中的相对路径
    file_size = db.Column(db.BigInteger, default=0)  # 文件大小（字节）
    file_type = db.Column(db.String(50))  # MIME类型
    md5_hash = db.Column(db.String(32), index=True)  # MD5校验值
    is_encrypted = db.Column(db.Boolean, default=False)
    parent_dir_id = db.Column(db.Integer, db.ForeignKey('directories.id'), nullable=True, index=True)

    # 权限字段
    permissions = db.Column(db.String(10), default='rwd')  # 权限：r(读) w(写) d(删除)
    is_public = db.Column(db.Boolean, default=False)  # 是否公开

    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at = db.Column(db.DateTime, nullable=True)  # 软删除标记

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'filename': self.filename,
            'file_path': self.file_path,
            'file_size': self.file_size,
            'file_size_human': self._format_file_size(self.file_size),
            'file_type': self.file_type,
            'md5_hash': self.md5_hash,
            'is_encrypted': self.is_encrypted,
            'parent_dir_id': self.parent_dir_id,
            'permissions': self.permissions,
            'is_public': self.is_public,
            'can_read': 'r' in self.permissions,
            'can_write': 'w' in self.permissions,
            'can_delete': 'd' in self.permissions,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'deleted_at': self.deleted_at.isoformat() if self.deleted_at else None,
            'is_deleted': self.deleted_at is not None
        }

    def has_permission(self, permission):
        """检查是否有指定权限

        :param permission: 'r'(读), 'w'(写), 'd'(删除)
        :return: True/False
        """
        return permission in self.permissions

    def grant_permission(self, permission):
        """授予权限"""
        if permission not in self.permissions:
            self.permissions += permission

    def revoke_permission(self, permission):
        """撤销权限"""
        self.permissions = self.permissions.replace(permission, '')

    @staticmethod
    def _format_file_size(size):
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024.0:
                return f"{size:.2f} {unit}"
            size /= 1024.0
        return f"{size:.2f} PB"

    def __repr__(self):
        return f'<File {self.filename}>'
