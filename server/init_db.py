"""
数据库初始化脚本
运行此脚本创建所有数据表
"""

from app import create_app, db
from app.models import User, File, Directory, AuditLog

def init_database():
    """初始化数据库"""
    app = create_app('development')

    with app.app_context():
        # 创建所有表
        db.create_all()
        print("Database tables created successfully!")

        # 显示创建的表
        inspector = db.inspect(db.engine)
        tables = inspector.get_table_names()
        print(f"\nCreated tables: {', '.join(tables)}")

def drop_database():
    """删除所有表（谨慎使用）"""
    app = create_app('development')

    with app.app_context():
        response = input("Are you sure you want to drop all tables? This cannot be undone! (yes/no): ")
        if response.lower() == 'yes':
            db.drop_all()
            print("All tables dropped!")
        else:
            print("Operation cancelled.")

if __name__ == '__main__':
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == 'drop':
        drop_database()
    else:
        init_database()
