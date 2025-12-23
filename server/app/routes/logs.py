from flask import Blueprint, request, jsonify, Response
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.log import AuditLog
from app import db
import csv
import json
from io import StringIO
from datetime import datetime

bp = Blueprint('logs', __name__, url_prefix='/api/logs')

@bp.route('/query', methods=['GET'])
@jwt_required()
def query_logs():
    """查询操作日志"""
    user_id = int(get_jwt_identity())

    # 获取参数
    start_date = request.args.get('start_date', None)
    end_date = request.args.get('end_date', None)
    action_type = request.args.get('action_type', None)
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 20, type=int)

    # 构建查询
    query = AuditLog.query.filter_by(user_id=user_id)

    # 日期范围过滤
    if start_date:
        try:
            start_dt = datetime.fromisoformat(start_date)
            query = query.filter(AuditLog.created_at >= start_dt)
        except ValueError:
            pass

    if end_date:
        try:
            end_dt = datetime.fromisoformat(end_date)
            query = query.filter(AuditLog.created_at <= end_dt)
        except ValueError:
            pass

    # 操作类型过滤
    if action_type:
        query = query.filter(AuditLog.action == action_type)

    # 分页
    pagination = query.order_by(AuditLog.created_at.desc()).paginate(
        page=page, per_page=limit, error_out=False
    )

    logs = [log.to_dict() for log in pagination.items]

    return jsonify({
        'logs': logs,
        'total': pagination.total,
        'page': page,
        'pages': pagination.pages
    }), 200

@bp.route('/export', methods=['GET'])
@jwt_required()
def export_logs():
    """导出操作日志"""
    user_id = int(get_jwt_identity())

    # 获取参数
    start_date = request.args.get('start_date', None)
    end_date = request.args.get('end_date', None)
    action_type = request.args.get('action_type', None)
    format_type = request.args.get('format', 'csv')

    # 构建查询
    query = AuditLog.query.filter_by(user_id=user_id)

    if start_date:
        try:
            start_dt = datetime.fromisoformat(start_date)
            query = query.filter(AuditLog.created_at >= start_dt)
        except ValueError:
            pass

    if end_date:
        try:
            end_dt = datetime.fromisoformat(end_date)
            query = query.filter(AuditLog.created_at <= end_dt)
        except ValueError:
            pass

    if action_type:
        query = query.filter(AuditLog.action == action_type)

    logs = query.order_by(AuditLog.created_at.desc()).all()

    if format_type == 'csv':
        # 导出为CSV
        si = StringIO()
        writer = csv.writer(si)

        # 写入表头
        writer.writerow(['时间', '用户ID', '操作类型', '资源类型', '资源ID', 'IP地址', '状态', '详情'])

        # 写入数据
        for log in logs:
            writer.writerow([
                log.created_at.isoformat() if log.created_at else '',
                log.user_id,
                log.action,
                log.resource_type or '',
                log.resource_id or '',
                log.ip_address or '',
                log.status,
                log.details or ''
            ])

        output = si.getvalue()
        si.close()

        return Response(
            output,
            mimetype='text/csv',
            headers={'Content-Disposition': 'attachment; filename=audit_logs.csv'}
        )

    elif format_type == 'json':
        # 导出为JSON
        logs_data = [log.to_dict() for log in logs]

        return Response(
            json.dumps(logs_data, indent=2, ensure_ascii=False),
            mimetype='application/json',
            headers={'Content-Disposition': 'attachment; filename=audit_logs.json'}
        )

    else:
        return jsonify({'error': '不支持的导出格式'}), 400

@bp.route('/stats', methods=['GET'])
@jwt_required()
def get_stats():
    """获取日志统计"""
    user_id = int(get_jwt_identity())

    # 获取今日操作总数
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_count = AuditLog.query.filter(
        AuditLog.user_id == user_id,
        AuditLog.created_at >= today_start
    ).count()

    # 获取今日失败操作数
    today_failed = AuditLog.query.filter(
        AuditLog.user_id == user_id,
        AuditLog.created_at >= today_start,
        AuditLog.status == 'failed'
    ).count()

    # 获取最频繁的操作类型
    from sqlalchemy import func
    top_actions = db.session.query(
        AuditLog.action,
        func.count(AuditLog.id).label('count')
    ).filter(
        AuditLog.user_id == user_id
    ).group_by(
        AuditLog.action
    ).order_by(
        func.count(AuditLog.id).desc()
    ).limit(5).all()

    stats = {
        'today_total': today_count,
        'today_failed': today_failed,
        'top_actions': [{'action': action, 'count': count} for action, count in top_actions]
    }

    return jsonify({'stats': stats}), 200
