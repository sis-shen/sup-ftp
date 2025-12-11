from app import create_app, db
from app.models import User, File, Directory, AuditLog
import os
import sys

# 创建应用实例
config_name = os.getenv('FLASK_ENV', 'development')
app = create_app(config_name)

@app.shell_context_processor
def make_shell_context():
    """为Flask shell提供上下文"""
    return {
        'db': db,
        'User': User,
        'File': File,
        'Directory': Directory,
        'AuditLog': AuditLog
    }

@app.cli.command('init-db')
def init_db():
    """初始化数据库"""
    with app.app_context():
        db.create_all()
        print('Database initialized.')

@app.cli.command('drop-db')
def drop_db():
    """删除所有数据库表"""
    with app.app_context():
        if input('Are you sure you want to drop all tables? (yes/no): ') == 'yes':
            db.drop_all()
            print('All tables dropped.')

if __name__ == '__main__':
    # 支持命令行参数
    if len(sys.argv) > 1:
        if sys.argv[1] == 'init-db':
            with app.app_context():
                db.create_all()
                print('Database initialized.')
        elif sys.argv[1] == 'drop-db':
            with app.app_context():
                if input('Are you sure you want to drop all tables? (yes/no): ') == 'yes':
                    db.drop_all()
                    print('All tables dropped.')
        else:
            print(f'Unknown command: {sys.argv[1]}')
    else:
        app.run(host='0.0.0.0', port=5000, debug=True)
