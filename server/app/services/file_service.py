import os
import uuid
import shutil
from werkzeug.utils import secure_filename
from app import db
from app.models.file import File
from app.models.directory import Directory
from app.models.user import User
from app.utils.crypto import calculate_md5
from app.utils.validators import validate_filename, validate_path
from datetime import datetime

class FileService:
    """文件服务类"""

    @staticmethod
    def get_user_storage_path(user_id):
        """获取用户存储路径"""
        from flask import current_app
        base_path = current_app.config['UPLOAD_FOLDER']
        user_path = os.path.join(base_path, str(user_id))
        os.makedirs(user_path, exist_ok=True)
        return user_path

    @staticmethod
    def save_uploaded_file(file, user_id, parent_dir_id=None, relative_path=''):
        """
        保存上传的文件

        :param file: 上传的文件对象
        :param user_id: 用户ID
        :param parent_dir_id: 父目录ID
        :param relative_path: 相对路径
        :return: File对象或None
        """
        try:
            # 验证文件名
            is_valid, safe_name = validate_filename(file.filename)
            if not is_valid:
                return None, safe_name

            # 生成存储文件名
            file_ext = os.path.splitext(safe_name)[1]
            stored_name = f"{uuid.uuid4()}{file_ext}"

            # 获取用户存储路径
            user_path = FileService.get_user_storage_path(user_id)

            # 完整存储路径
            if relative_path:
                storage_dir = os.path.join(user_path, relative_path)
                os.makedirs(storage_dir, exist_ok=True)
                file_storage_path = os.path.join(storage_dir, stored_name)
                db_file_path = os.path.join(relative_path, stored_name)
            else:
                file_storage_path = os.path.join(user_path, stored_name)
                db_file_path = stored_name

            # 保存文件
            file.save(file_storage_path)

            # 计算文件大小和MD5
            file_size = os.path.getsize(file_storage_path)
            md5_hash = calculate_md5(file_storage_path)

            # 检查用户配额
            user = User.query.get(user_id)
            if user.storage_used + file_size > user.storage_quota:
                os.remove(file_storage_path)
                return None, "存储空间不足"

            # 创建文件记录
            file_record = File(
                user_id=user_id,
                filename=safe_name,
                stored_name=stored_name,
                file_path=db_file_path,
                file_size=file_size,
                file_type=file.content_type,
                md5_hash=md5_hash,
                parent_dir_id=parent_dir_id
            )

            db.session.add(file_record)

            # 更新用户存储使用量
            user.storage_used += file_size
            db.session.commit()

            return file_record, None

        except Exception as e:
            db.session.rollback()
            return None, str(e)

    @staticmethod
    def delete_file(file_id, user_id):
        """删除文件（软删除）"""
        try:
            file_record = File.query.filter_by(id=file_id, user_id=user_id, deleted_at=None).first()
            if not file_record:
                return False, "文件不存在"

            # 标记为已删除
            file_record.deleted_at = datetime.utcnow()

            # 移动到回收站
            user_path = FileService.get_user_storage_path(user_id)
            trash_path = os.path.join(user_path, '.trash')
            os.makedirs(trash_path, exist_ok=True)

            old_path = os.path.join(user_path, file_record.file_path)
            new_path = os.path.join(trash_path, file_record.stored_name)

            if os.path.exists(old_path):
                shutil.move(old_path, new_path)

            # 更新用户存储使用量
            user = User.query.get(user_id)
            user.storage_used -= file_record.file_size
            if user.storage_used < 0:
                user.storage_used = 0

            db.session.commit()
            return True, None

        except Exception as e:
            db.session.rollback()
            return False, str(e)

    @staticmethod
    def rename_file(file_id, user_id, new_name):
        """重命名文件"""
        try:
            # 验证新文件名
            is_valid, safe_name = validate_filename(new_name)
            if not is_valid:
                return False, safe_name

            file_record = File.query.filter_by(id=file_id, user_id=user_id, deleted_at=None).first()
            if not file_record:
                return False, "文件不存在"

            file_record.filename = safe_name
            file_record.updated_at = datetime.utcnow()

            db.session.commit()
            return True, None

        except Exception as e:
            db.session.rollback()
            return False, str(e)

    @staticmethod
    def get_file_path(file_id, user_id):
        """获取文件物理路径"""
        file_record = File.query.filter_by(id=file_id, user_id=user_id, deleted_at=None).first()
        if not file_record:
            return None

        user_path = FileService.get_user_storage_path(user_id)
        return os.path.join(user_path, file_record.file_path)

    @staticmethod
    def search_files(user_id, keyword, file_type=None, size_range=None, date_range=None):
        """搜索文件"""
        query = File.query.filter_by(user_id=user_id, deleted_at=None)

        # 关键词搜索
        if keyword:
            query = query.filter(File.filename.like(f'%{keyword}%'))

        # 文件类型过滤 - 支持类型类别
        if file_type:
            type_mapping = {
                'image': ['image/%'],
                'document': ['application/pdf', 'application/msword',
                            'application/vnd.openxmlformats-officedocument%',
                            'text/%'],
                'video': ['video/%'],
                'audio': ['audio/%'],
                'archive': ['application/zip', 'application/x-rar%',
                           'application/x-7z%', 'application/x-tar%',
                           'application/gzip'],
                'code': ['text/x-%', 'application/javascript',
                        'application/json', 'application/xml']
            }

            if file_type in type_mapping:
                # 使用 OR 条件匹配多个 MIME 类型
                type_conditions = []
                for mime_pattern in type_mapping[file_type]:
                    type_conditions.append(File.file_type.like(mime_pattern))

                from sqlalchemy import or_
                query = query.filter(or_(*type_conditions))
            else:
                # 如果不是预定义类型，直接按 MIME 类型匹配
                query = query.filter(File.file_type.like(f'{file_type}%'))

        # 大小范围过滤
        if size_range:
            min_size, max_size = size_range
            if min_size:
                query = query.filter(File.file_size >= min_size)
            if max_size:
                query = query.filter(File.file_size <= max_size)

        # 日期范围过滤
        if date_range:
            start_date, end_date = date_range
            if start_date:
                query = query.filter(File.created_at >= start_date)
            if end_date:
                query = query.filter(File.created_at <= end_date)

        return query.all()
