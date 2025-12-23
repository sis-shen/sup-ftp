from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.file import File
from app.services.file_service import FileService
from app.utils.logger import log_audit
import os

bp = Blueprint('files', __name__, url_prefix='/api/files')

@bp.route('/list', methods=['GET'])
@jwt_required()
def list_files():
    """获取文件列表"""
    user_id = int(get_jwt_identity())

    # 获取参数
    path = request.args.get('path', '/')
    parent_dir_id = request.args.get('parent_dir_id', None, type=int)
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 20, type=int)

    # 构建查询
    query = File.query.filter_by(user_id=user_id, deleted_at=None)

    if parent_dir_id:
        query = query.filter_by(parent_dir_id=parent_dir_id)
    else:
        query = query.filter_by(parent_dir_id=None)

    # 分页
    pagination = query.order_by(File.created_at.desc()).paginate(
        page=page, per_page=limit, error_out=False
    )

    files = [f.to_dict() for f in pagination.items]

    return jsonify({
        'files': files,
        'total': pagination.total,
        'page': page,
        'pages': pagination.pages,
        'current_path': path
    }), 200

@bp.route('/upload', methods=['POST'])
@jwt_required()
def upload_file():
    """上传文件"""
    user_id = int(get_jwt_identity())

    if 'file' not in request.files:
        return jsonify({'error': '没有文件'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': '文件名为空'}), 400

    # 获取参数
    parent_dir_id = request.form.get('parent_dir_id', None, type=int)
    relative_path = request.form.get('path', '')

    # 保存文件
    file_record, error = FileService.save_uploaded_file(
        file, user_id, parent_dir_id, relative_path
    )

    if file_record:
        # 记录审计日志
        log_audit(user_id, 'upload', 'file', file_record.id, {
            'filename': file_record.filename,
            'size': file_record.file_size
        }, 'success')

        return jsonify({
            'message': '上传成功',
            'file': file_record.to_dict()
        }), 201
    else:
        log_audit(user_id, 'upload', 'file', None, {
            'filename': file.filename,
            'error': error
        }, 'failed')
        return jsonify({'error': error}), 400

@bp.route('/download/<int:file_id>', methods=['GET'])
@jwt_required()
def download_file(file_id):
    """下载文件"""
    user_id = int(get_jwt_identity())

    # 获取文件记录
    file_record = File.query.filter_by(id=file_id, user_id=user_id, deleted_at=None).first()

    if not file_record:
        return jsonify({'error': '文件不存在'}), 404

    # 检查读取权限
    if not file_record.has_permission('r'):
        log_audit(user_id, 'download', 'file', file_id, {
            'filename': file_record.filename,
            'error': '没有读取权限'
        }, 'failed')
        return jsonify({'error': '没有读取权限'}), 403

    # 获取文件路径
    file_path = FileService.get_file_path(file_id, user_id)

    if not file_path or not os.path.exists(file_path):
        return jsonify({'error': '文件不存在'}), 404

    # 记录审计日志
    log_audit(user_id, 'download', 'file', file_id, {
        'filename': file_record.filename
    }, 'success')

    return send_file(
        file_path,
        as_attachment=True,
        download_name=file_record.filename
    )

@bp.route('/delete', methods=['DELETE'])
@jwt_required()
def delete_files():
    """删除文件"""
    user_id = int(get_jwt_identity())
    data = request.get_json()

    if not data or 'file_ids' not in data:
        return jsonify({'error': '缺少参数'}), 400

    file_ids = data['file_ids']
    deleted_count = 0
    errors = []

    for file_id in file_ids:
        # 检查文件是否存在且属于当前用户
        file_record = File.query.filter_by(id=file_id, user_id=user_id, deleted_at=None).first()

        if not file_record:
            errors.append({'file_id': file_id, 'error': '文件不存在'})
            continue

        # 检查删除权限
        if not file_record.has_permission('d'):
            errors.append({'file_id': file_id, 'error': '没有删除权限'})
            log_audit(user_id, 'delete', 'file', file_id, {'error': '没有删除权限'}, 'failed')
            continue

        success, error = FileService.delete_file(file_id, user_id)
        if success:
            deleted_count += 1
            log_audit(user_id, 'delete', 'file', file_id, {}, 'success')
        else:
            errors.append({'file_id': file_id, 'error': error})
            log_audit(user_id, 'delete', 'file', file_id, {'error': error}, 'failed')

    return jsonify({
        'message': f'成功删除 {deleted_count} 个文件',
        'deleted_count': deleted_count,
        'errors': errors
    }), 200

@bp.route('/rename', methods=['PUT'])
@jwt_required()
def rename_file():
    """重命名文件"""
    user_id = int(get_jwt_identity())
    data = request.get_json()

    if not data or 'file_id' not in data or 'new_name' not in data:
        return jsonify({'error': '缺少参数'}), 400

    file_id = data['file_id']
    new_name = data['new_name']

    # 检查文件是否存在且属于当前用户
    file_record = File.query.filter_by(id=file_id, user_id=user_id, deleted_at=None).first()

    if not file_record:
        return jsonify({'error': '文件不存在'}), 404

    # 检查写入权限
    if not file_record.has_permission('w'):
        log_audit(user_id, 'rename', 'file', file_id, {
            'new_name': new_name,
            'error': '没有写入权限'
        }, 'failed')
        return jsonify({'error': '没有写入权限'}), 403

    success, error = FileService.rename_file(file_id, user_id, new_name)

    if success:
        file_record = File.query.get(file_id)
        log_audit(user_id, 'rename', 'file', file_id, {
            'new_name': new_name
        }, 'success')

        return jsonify({
            'message': '重命名成功',
            'file': file_record.to_dict()
        }), 200
    else:
        log_audit(user_id, 'rename', 'file', file_id, {
            'new_name': new_name,
            'error': error
        }, 'failed')
        return jsonify({'error': error}), 400

@bp.route('/search', methods=['GET'])
@jwt_required()
def search_files():
    """搜索文件"""
    user_id = int(get_jwt_identity())

    keyword = request.args.get('keyword', '')
    file_type = request.args.get('type', None)

    # 大小范围
    min_size = request.args.get('min_size', None, type=int)
    max_size = request.args.get('max_size', None, type=int)
    size_range = (min_size, max_size) if min_size or max_size else None

    # 日期范围
    start_date = request.args.get('start_date', None)
    end_date = request.args.get('end_date', None)
    date_range = (start_date, end_date) if start_date or end_date else None

    # 搜索
    results = FileService.search_files(
        user_id, keyword, file_type, size_range, date_range
    )

    log_audit(user_id, 'search', 'file', None, {
        'keyword': keyword,
        'count': len(results)
    }, 'success')

    return jsonify({
        'results': [f.to_dict() for f in results],
        'count': len(results)
    }), 200

@bp.route('/info/<int:file_id>', methods=['GET'])
@jwt_required()
def get_file_info(file_id):
    """获取文件详情"""
    user_id = int(get_jwt_identity())

    file_record = File.query.filter_by(id=file_id, user_id=user_id, deleted_at=None).first()

    if not file_record:
        return jsonify({'error': '文件不存在'}), 404

    return jsonify({'file': file_record.to_dict()}), 200

@bp.route('/permissions/<int:file_id>', methods=['PUT'])
@jwt_required()
def update_permissions(file_id):
    """更新文件权限"""
    user_id = int(get_jwt_identity())
    data = request.get_json()

    if not data or 'permissions' not in data:
        return jsonify({'error': '缺少权限参数'}), 400

    permissions = data['permissions']

    # 验证权限格式
    valid_perms = set('rwd')
    if not all(p in valid_perms for p in permissions):
        return jsonify({'error': '无效的权限字符，只能使用 r(读) w(写) d(删除)'}), 400

    # 查找文件
    file_record = File.query.filter_by(id=file_id, user_id=user_id, deleted_at=None).first()

    if not file_record:
        return jsonify({'error': '文件不存在'}), 404

    try:
        # 更新权限
        old_permissions = file_record.permissions
        file_record.permissions = permissions

        # 更新is_public字段（如果提供）
        if 'is_public' in data:
            file_record.is_public = data['is_public']

        db.session.commit()

        log_audit(user_id, 'update_permissions', 'file', file_id, {
            'old_permissions': old_permissions,
            'new_permissions': permissions,
            'is_public': file_record.is_public
        }, 'success')

        return jsonify({
            'message': '权限更新成功',
            'file': file_record.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        log_audit(user_id, 'update_permissions', 'file', file_id, {
            'error': str(e)
        }, 'failed')
        return jsonify({'error': str(e)}), 500
