from datetime import datetime
from app import db

class Directory(db.Model):
    """目录模型"""
    __tablename__ = 'directories'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    dirname = db.Column(db.String(255), nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey('directories.id'), nullable=True, index=True)
    path = db.Column(db.String(1000), nullable=False)  # 完整路径
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 关系
    files = db.relationship('File', backref='parent_dir', lazy='dynamic', cascade='all, delete-orphan')
    children = db.relationship('Directory', backref=db.backref('parent', remote_side=[id]), lazy='dynamic', cascade='all, delete-orphan')

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'dirname': self.dirname,
            'parent_id': self.parent_id,
            'path': self.path,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def to_tree_dict(self):
        """转换为树形结构字典"""
        return {
            'id': self.id,
            'label': self.dirname,
            'path': self.path,
            'children': [child.to_tree_dict() for child in self.children.all()]
        }

    def __repr__(self):
        return f'<Directory {self.path}>'
