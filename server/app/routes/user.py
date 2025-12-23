from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.user import User
from app import db

bp = Blueprint('user', __name__, url_prefix='/api/user')

@bp.route('/info', methods=['GET'])
@jwt_required()
def get_user_info():
    """获取用户信息"""
    user_id = int(get_jwt_identity())

    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': '用户不存在'}), 404

    return jsonify({'user': user.to_dict()}), 200

@bp.route('/update', methods=['PUT'])
@jwt_required()
def update_user_info():
    """更新用户信息"""
    user_id = int(get_jwt_identity())
    data = request.get_json()

    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': '用户不存在'}), 404

    try:
        # 这里可以根据需要添加更多可更新的字段
        # 目前只是示例

        db.session.commit()

        return jsonify({
            'message': '更新成功',
            'user': user.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/storage', methods=['GET'])
@jwt_required()
def get_storage_info():
    """获取存储空间信息"""
    user_id = int(get_jwt_identity())

    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': '用户不存在'}), 404

    storage_info = {
        'quota': user.storage_quota,
        'used': user.storage_used,
        'available': user.storage_quota - user.storage_used,
        'percent': round((user.storage_used / user.storage_quota) * 100, 2) if user.storage_quota > 0 else 0
    }

    return jsonify({'storage': storage_info}), 200
