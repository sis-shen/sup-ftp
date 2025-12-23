from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.directory import Directory
from app.utils.logger import log_audit
from app.utils.validators import validate_filename
import os

bp = Blueprint('dirs', __name__, url_prefix='/api/dirs')

@bp.route('/create', methods=['POST'])
@jwt_required()
def create_directory():
    """创建目录"""
    user_id = int(get_jwt_identity())
    data = request.get_json()

    if not data or 'dirname' not in data:
        return jsonify({'error': '目录名不能为空'}), 400

    dirname = data['dirname']
    parent_id = data.get('parent_id', None)

    # 验证目录名
    is_valid, safe_name = validate_filename(dirname)
    if not is_valid:
        return jsonify({'error': safe_name}), 400

    try:
        # 构建路径
        if parent_id:
            parent = Directory.query.filter_by(id=parent_id, user_id=user_id).first()
            if not parent:
                return jsonify({'error': '父目录不存在'}), 404
            path = f"{parent.path}/{safe_name}"
        else:
            path = f"/{safe_name}"

        # 检查是否已存在
        existing = Directory.query.filter_by(
            user_id=user_id,
            path=path
        ).first()

        if existing:
            return jsonify({'error': '目录已存在'}), 400

        # 创建目录记录
        directory = Directory(
            user_id=user_id,
            dirname=safe_name,
            parent_id=parent_id,
            path=path
        )

        db.session.add(directory)
        db.session.commit()

        # 创建物理目录
        from flask import current_app
        user_storage_path = os.path.join(
            current_app.config['UPLOAD_FOLDER'],
            str(user_id)
        )
        physical_path = os.path.join(user_storage_path, path.lstrip('/'))
        os.makedirs(physical_path, exist_ok=True)

        log_audit(user_id, 'create_directory', 'directory', directory.id, {
            'dirname': safe_name,
            'path': path
        }, 'success')

        return jsonify({
            'message': '目录创建成功',
            'directory': directory.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/delete', methods=['DELETE'])
@jwt_required()
def delete_directory():
    """删除目录"""
    user_id = int(get_jwt_identity())
    data = request.get_json()

    if not data or 'dir_id' not in data:
        return jsonify({'error': '缺少参数'}), 400

    dir_id = data['dir_id']

    directory = Directory.query.filter_by(id=dir_id, user_id=user_id).first()

    if not directory:
        return jsonify({'error': '目录不存在'}), 404

    # 检查删除权限
    if not directory.has_permission('d'):
        log_audit(user_id, 'delete_directory', 'directory', dir_id, {
            'dirname': directory.dirname,
            'error': '没有删除权限'
        }, 'failed')
        return jsonify({'error': '没有删除权限'}), 403

    try:
        # 递归删除子目录和文件（通过cascade）
        db.session.delete(directory)
        db.session.commit()

        log_audit(user_id, 'delete_directory', 'directory', dir_id, {
            'dirname': directory.dirname
        }, 'success')

        return jsonify({'message': '目录删除成功'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/tree', methods=['GET'])
@jwt_required()
def get_directory_tree():
    """获取目录树"""
    user_id = int(get_jwt_identity())

    # 获取根目录
    root_dirs = Directory.query.filter_by(
        user_id=user_id,
        parent_id=None
    ).all()

    tree = []
    for root in root_dirs:
        tree.append(root.to_tree_dict())

    return jsonify({'tree': tree}), 200

@bp.route('/list/<int:dir_id>', methods=['GET'])
@jwt_required()
def list_directory(dir_id):
    """列出目录内容"""
    user_id = int(get_jwt_identity())

    directory = Directory.query.filter_by(id=dir_id, user_id=user_id).first()

    if not directory:
        return jsonify({'error': '目录不存在'}), 404

    # 获取子目录
    subdirs = Directory.query.filter_by(
        user_id=user_id,
        parent_id=dir_id
    ).all()

    # 获取文件
    from app.models.file import File
    files = File.query.filter_by(
        user_id=user_id,
        parent_dir_id=dir_id,
        deleted_at=None
    ).all()

    return jsonify({
        'directory': directory.to_dict(),
        'subdirs': [d.to_dict() for d in subdirs],
        'files': [f.to_dict() for f in files]
    }), 200

@bp.route('/permissions/<int:dir_id>', methods=['PUT'])
@jwt_required()
def update_permissions(dir_id):
    """更新目录权限"""
    user_id = int(get_jwt_identity())
    data = request.get_json()

    if not data or 'permissions' not in data:
        return jsonify({'error': '缺少权限参数'}), 400

    permissions = data['permissions']

    # 验证权限格式
    valid_perms = set('rwd')
    if not all(p in valid_perms for p in permissions):
        return jsonify({'error': '无效的权限字符，只能使用 r(读) w(写) d(删除)'}), 400

    # 查找目录
    directory = Directory.query.filter_by(id=dir_id, user_id=user_id).first()

    if not directory:
        return jsonify({'error': '目录不存在'}), 404

    try:
        # 更新权限
        old_permissions = directory.permissions
        directory.permissions = permissions

        # 更新is_public字段（如果提供）
        if 'is_public' in data:
            directory.is_public = data['is_public']

        db.session.commit()

        log_audit(user_id, 'update_permissions', 'directory', dir_id, {
            'old_permissions': old_permissions,
            'new_permissions': permissions,
            'is_public': directory.is_public
        }, 'success')

        return jsonify({
            'message': '权限更新成功',
            'directory': directory.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        log_audit(user_id, 'update_permissions', 'directory', dir_id, {
            'error': str(e)
        }, 'failed')
        return jsonify({'error': str(e)}), 500
