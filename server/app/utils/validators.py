import re
from werkzeug.utils import secure_filename
import os

def validate_username(username: str) -> tuple:
    """
    验证用户名
    规则：3-20个字符，只允许字母、数字、下划线
    """
    if not username:
        return False, "用户名不能为空"

    if len(username) < 3 or len(username) > 20:
        return False, "用户名长度必须在3-20个字符之间"

    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return False, "用户名只能包含字母、数字和下划线"

    return True, ""

def validate_password(password: str) -> tuple:
    """
    验证密码强度
    规则：至少8位，包含字母和数字
    """
    if not password:
        return False, "密码不能为空"

    if len(password) < 8:
        return False, "密码长度至少为8位"

    if not re.search(r'[a-zA-Z]', password):
        return False, "密码必须包含字母"

    if not re.search(r'[0-9]', password):
        return False, "密码必须包含数字"

    return True, ""

def validate_filename(filename: str) -> tuple:
    """
    验证文件名
    防止特殊字符和路径遍历
    """
    if not filename:
        return False, "文件名不能为空"

    # 检查长度
    if len(filename) > 255:
        return False, "文件名过长（最多255个字符）"

    # 检查危险字符
    dangerous_chars = ['/', '\\', '..', '<', '>', ':', '"', '|', '?', '*', '\0']
    for char in dangerous_chars:
        if char in filename:
            return False, f"文件名不能包含特殊字符: {char}"

    # 使用werkzeug的secure_filename进一步处理
    safe_name = secure_filename(filename)
    if not safe_name:
        return False, "文件名无效"

    return True, safe_name

def validate_path(path: str, base_path: str) -> tuple:
    """
    验证路径安全性
    防止目录遍历攻击
    """
    if not path:
        return False, "路径不能为空"

    # 规范化路径
    abs_path = os.path.abspath(os.path.join(base_path, path))
    abs_base = os.path.abspath(base_path)

    # 确保路径在基础路径内
    if not abs_path.startswith(abs_base):
        return False, "非法路径访问"

    return True, abs_path

def validate_file_size(size: int, max_size: int = 500 * 1024 * 1024) -> tuple:
    """
    验证文件大小
    """
    if size <= 0:
        return False, "文件大小无效"

    if size > max_size:
        return False, f"文件过大（最大{max_size // (1024*1024)}MB）"

    return True, ""

def sanitize_input(text: str) -> str:
    """
    清理用户输入，防止XSS和SQL注入
    """
    if not text:
        return ""

    # 移除HTML标签
    text = re.sub(r'<[^>]+>', '', text)

    # 转义特殊字符
    text = text.replace("'", "\\'").replace('"', '\\"')

    return text.strip()

def allowed_file(filename: str, allowed_extensions: set) -> bool:
    """
    检查文件扩展名是否允许
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions
