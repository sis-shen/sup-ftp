from app import db, bcrypt
from app.models.user import User
from app.utils.validators import validate_username, validate_password
from flask_jwt_extended import create_access_token, create_refresh_token
import os

class AuthService:
    """认证服务类"""

    @staticmethod
    def register(username, password):
        """
        用户注册

        :param username: 用户名
        :param password: 密码
        :return: (success, message, user/None)
        """
        try:
            # 验证用户名
            is_valid, msg = validate_username(username)
            if not is_valid:
                return False, msg, None

            # 验证密码
            is_valid, msg = validate_password(password)
            if not is_valid:
                return False, msg, None

            # 检查用户名是否已存在
            if User.query.filter_by(username=username).first():
                return False, "用户名已存在", None

            # 加密密码
            password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

            # 创建用户
            user = User(
                username=username,
                password_hash=password_hash
            )

            db.session.add(user)
            db.session.commit()

            # 创建用户存储目录
            from flask import current_app
            user_storage_path = os.path.join(
                current_app.config['UPLOAD_FOLDER'],
                str(user.id)
            )
            os.makedirs(user_storage_path, exist_ok=True)

            return True, "注册成功", user

        except Exception as e:
            db.session.rollback()
            return False, f"注册失败: {str(e)}", None

    @staticmethod
    def login(username, password):
        """
        用户登录

        :param username: 用户名
        :param password: 密码
        :return: (success, message, tokens/None)
        """
        try:
            # 查找用户
            user = User.query.filter_by(username=username).first()

            if not user:
                return False, "用户名或密码错误", None

            # 验证密码
            if not bcrypt.check_password_hash(user.password_hash, password):
                return False, "用户名或密码错误", None

            # 生成token
            access_token = create_access_token(identity=str(user.id))
            refresh_token = create_refresh_token(identity=str(user.id))

            tokens = {
                'access_token': access_token,
                'refresh_token': refresh_token,
                'user_info': user.to_dict()
            }

            return True, "登录成功", tokens

        except Exception as e:
            return False, f"登录失败: {str(e)}", None

    @staticmethod
    def change_password(user_id, old_password, new_password):
        """
        修改密码

        :param user_id: 用户ID
        :param old_password: 旧密码
        :param new_password: 新密码
        :return: (success, message)
        """
        try:
            user = User.query.get(user_id)
            if not user:
                return False, "用户不存在"

            # 验证旧密码
            if not bcrypt.check_password_hash(user.password_hash, old_password):
                return False, "原密码错误"

            # 验证新密码
            is_valid, msg = validate_password(new_password)
            if not is_valid:
                return False, msg

            # 更新密码
            user.password_hash = bcrypt.generate_password_hash(new_password).decode('utf-8')
            db.session.commit()

            return True, "密码修改成功"

        except Exception as e:
            db.session.rollback()
            return False, f"密码修改失败: {str(e)}"
