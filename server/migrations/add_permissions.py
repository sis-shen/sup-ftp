"""
数据库迁移脚本：添加权限字段
为files和directories表添加permissions和is_public字段
执行方式：python migrations/add_permissions.py
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from sqlalchemy import text

def upgrade():
    """升级数据库：添加权限字段"""
    app = create_app('development')

    with app.app_context():
        try:
            # 为files表添加权限字段
            print("正在为files表添加permissions字段...")
            db.session.execute(text(
                "ALTER TABLE files ADD COLUMN permissions VARCHAR(10) DEFAULT 'rwd'"
            ))

            print("正在为files表添加is_public字段...")
            db.session.execute(text(
                "ALTER TABLE files ADD COLUMN is_public BOOLEAN DEFAULT FALSE"
            ))

            # 为directories表添加权限字段
            print("正在为directories表添加permissions字段...")
            db.session.execute(text(
                "ALTER TABLE directories ADD COLUMN permissions VARCHAR(10) DEFAULT 'rwd'"
            ))

            print("正在为directories表添加is_public字段...")
            db.session.execute(text(
                "ALTER TABLE directories ADD COLUMN is_public BOOLEAN DEFAULT FALSE"
            ))

            # 提交更改
            db.session.commit()

            print("✅ 权限字段添加成功！")
            print("\n新增字段说明：")
            print("- permissions: 权限字符串 (r=读, w=写, d=删除)")
            print("- is_public: 是否公开 (TRUE/FALSE)")
            print("\n默认权限：rwd (完全权限)")

        except Exception as e:
            db.session.rollback()
            print(f"❌ 迁移失败: {str(e)}")
            print("\n可能的原因：")
            print("1. 字段已存在（已经执行过此迁移）")
            print("2. 数据库连接失败")
            print("3. 权限不足")
            raise

def downgrade():
    """降级数据库：删除权限字段"""
    app = create_app('development')

    with app.app_context():
        try:
            print("正在删除权限字段...")

            # 删除files表的权限字段
            db.session.execute(text("ALTER TABLE files DROP COLUMN permissions"))
            db.session.execute(text("ALTER TABLE files DROP COLUMN is_public"))

            # 删除directories表的权限字段
            db.session.execute(text("ALTER TABLE directories DROP COLUMN permissions"))
            db.session.execute(text("ALTER TABLE directories DROP COLUMN is_public"))

            db.session.commit()
            print("✅ 权限字段删除成功！")

        except Exception as e:
            db.session.rollback()
            print(f"❌ 回滚失败: {str(e)}")
            raise

if __name__ == '__main__':
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == 'downgrade':
        print("⚠️  警告：即将删除权限字段！")
        confirm = input("确定要继续吗？(yes/no): ")
        if confirm.lower() == 'yes':
            downgrade()
        else:
            print("操作已取消")
    else:
        print("=" * 50)
        print("数据库迁移：添加文件权限功能")
        print("=" * 50)
        upgrade()
