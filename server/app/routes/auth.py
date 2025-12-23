from flask import Blueprint, request, jsonify
from app.services.auth_service import AuthService
from app.utils.logger import log_audit
from flask_jwt_extended import jwt_required, get_jwt_identity

bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@bp.route('/register', methods=['POST'])
def register():
    """用户注册"""
    data = request.get_json()

    if not data or 'username' not in data or 'password' not in data:
        return jsonify({'error': '用户名和密码不能为空'}), 400

    username = data['username']
    password = data['password']

    success, message, user = AuthService.register(username, password)

    if success:
        # 记录审计日志
        log_audit(user.id, 'register', 'user', user.id, {
            'username': username
        }, 'success')

        return jsonify({
            'message': message,
            'user': user.to_dict()
        }), 201
    else:
        return jsonify({'error': message}), 400

@bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    data = request.get_json()

    if not data or 'username' not in data or 'password' not in data:
        return jsonify({'error': '用户名和密码不能为空'}), 400

    username = data['username']
    password = data['password']

    success, message, tokens = AuthService.login(username, password)

    if success:
        # 记录审计日志
        user_id = tokens['user_info']['id']
        log_audit(user_id, 'login', 'user', user_id, {
            'username': username
        }, 'success')

        return jsonify({
            'message': message,
            'token': tokens['access_token'],
            'refresh_token': tokens['refresh_token'],
            'user': tokens['user_info']
        }), 200
    else:
        # 记录失败的登录尝试
        return jsonify({'error': message}), 401

@bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """用户登出"""
    user_id = int(get_jwt_identity())

    # 记录审计日志
    log_audit(user_id, 'logout', 'user', user_id, {}, 'success')

    return jsonify({'message': '登出成功'}), 200

@bp.route('/change-password', methods=['PUT'])
@jwt_required()
def change_password():
    """修改密码"""
    user_id = int(get_jwt_identity())
    data = request.get_json()

    if not data or 'old_password' not in data or 'new_password' not in data:
        return jsonify({'error': '参数不完整'}), 400

    success, message = AuthService.change_password(
        user_id,
        data['old_password'],
        data['new_password']
    )

    if success:
        log_audit(user_id, 'change_password', 'user', user_id, {}, 'success')
        return jsonify({'message': message}), 200
    else:
        log_audit(user_id, 'change_password', 'user', user_id, {}, 'failed')
        return jsonify({'error': message}), 400

@bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """刷新token"""
    from flask_jwt_extended import create_access_token
    user_id = get_jwt_identity()
    new_token = create_access_token(identity=user_id)

    return jsonify({'token': new_token}), 200
