import logging
import os
from logging.handlers import RotatingFileHandler
from flask import request, has_request_context
from datetime import datetime
import json
from app import db
from app.models.log import AuditLog

def setup_logger(app):
    """设置日志系统"""
    if not app.debug:
        # 确保日志目录存在
        if not os.path.exists(app.config['LOG_FOLDER']):
            os.makedirs(app.config['LOG_FOLDER'])

        # 文件处理器
        file_handler = RotatingFileHandler(
            app.config['LOG_FILE'],
            maxBytes=app.config['LOG_MAX_BYTES'],
            backupCount=app.config['LOG_BACKUP_COUNT']
        )
        file_handler.setFormatter(logging.Formatter(
            '[%(asctime)s] %(levelname)s in %(module)s: %(message)s'
        ))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)

    app.logger.setLevel(logging.INFO)
    app.logger.info('Application startup')

def log_audit(user_id, action, resource_type=None, resource_id=None,
              details=None, status='success'):
    """
    记录审计日志

    :param user_id: 用户ID
    :param action: 操作类型 (login, upload, download, delete等)
    :param resource_type: 资源类型 (file, directory, user)
    :param resource_id: 资源ID
    :param details: 详细信息（字典）
    :param status: 状态 (success, failed)
    """
    try:
        ip_address = None
        user_agent = None

        # 获取请求信息
        if has_request_context():
            ip_address = request.remote_addr
            user_agent = request.headers.get('User-Agent', '')[:255]

        # 创建审计日志
        log = AuditLog(
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details=json.dumps(details) if details else None,
            ip_address=ip_address,
            user_agent=user_agent,
            status=status
        )

        db.session.add(log)
        db.session.commit()

        return True
    except Exception as e:
        print(f"Audit log error: {e}")
        db.session.rollback()
        return False

def get_client_ip():
    """获取客户端IP地址"""
    if has_request_context():
        # 考虑代理情况
        if request.headers.get('X-Forwarded-For'):
            return request.headers.get('X-Forwarded-For').split(',')[0]
        elif request.headers.get('X-Real-IP'):
            return request.headers.get('X-Real-IP')
        else:
            return request.remote_addr
    return None

def format_datetime(dt):
    """格式化日期时间"""
    if dt:
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    return None
