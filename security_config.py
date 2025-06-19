"""
Security configuration for the sandbox environment
"""

import os
from typing import List, Dict

class SecurityConfig:
    """Security configuration for sandbox operations"""
    
    # 最大文件大小 (10MB)
    MAX_FILE_SIZE = 10 * 1024 * 1024
    
    # 最大执行时间 (秒)
    MAX_EXECUTION_TIME = 30
    
    # 允许的文件扩展名
    ALLOWED_FILE_EXTENSIONS = {
        '.txt', '.csv', '.json', '.py', '.md', '.html', '.xml', 
        '.xlsx', '.xls', '.pdf', '.png', '.jpg', '.jpeg', '.gif'
    }
    
    # 禁止的命令关键词
    FORBIDDEN_COMMANDS = {
        'rm -rf /', 'mkfs', 'dd', 'fdisk', 'mount', 'umount',
        'sudo', 'su', 'passwd', 'useradd', 'userdel', 'chown',
        'chmod 777', 'nc', 'telnet', 'ssh', 'ftp', 'wget',
        'curl http', 'curl https', 'systemctl', 'service',
        'iptables', 'ufw', 'firewall', 'netstat', 'ss',
        'ps aux', 'kill -9', 'killall', 'pkill'
    }
    
    # 安全的命令白名单
    SAFE_COMMANDS = {
        'ls', 'cat', 'head', 'tail', 'grep', 'awk', 'sed',
        'wc', 'sort', 'uniq', 'cut', 'find', 'echo', 'pwd',
        'python', 'python3', 'pip', 'pip3', 'jupyter',
        'pandas', 'numpy', 'matplotlib'
    }
    
    # Docker安全配置
    DOCKER_SECURITY_CONFIG = {
        'memory_limit': '512m',
        'cpu_limit': '1.0',
        'no_network': True,
        'read_only_root': False,  # 允许在/sandbox写入
        'drop_capabilities': ['ALL'],
        'add_capabilities': ['CHOWN', 'SETUID', 'SETGID'],
        'security_opts': ['no-new-privileges:true'],
        'tmpfs_size': '100m'
    }

    @staticmethod
    def is_safe_filename(filename: str) -> bool:
        """检查文件名是否安全"""
        # 防止目录遍历
        if '..' in filename or filename.startswith('/'):
            return False
        
        # 检查文件扩展名
        _, ext = os.path.splitext(filename.lower())
        if ext and ext not in SecurityConfig.ALLOWED_FILE_EXTENSIONS:
            return False
            
        # 防止特殊字符
        forbidden_chars = ['<', '>', '|', '&', ';', '`', '$']
        if any(char in filename for char in forbidden_chars):
            return False
            
        return True
    
    @staticmethod
    def is_safe_command(command: str) -> bool:
        """检查命令是否安全"""
        command_lower = command.lower().strip()
        
        # 检查禁止的命令
        for forbidden in SecurityConfig.FORBIDDEN_COMMANDS:
            if forbidden in command_lower:
                return False
        
        # 检查是否包含安全命令
        command_parts = command_lower.split()
        if command_parts:
            base_command = command_parts[0]
            # 提取命令名称（去除路径）
            base_command = os.path.basename(base_command)
            
            # 如果不在安全列表中，需要更严格的检查
            if base_command not in SecurityConfig.SAFE_COMMANDS:
                # 允许一些基本的shell操作
                if not any(safe in base_command for safe in ['python', 'pip', 'ls', 'cat', 'echo']):
                    return False
        
        return True
    
    @staticmethod
    def sanitize_path(path: str) -> str:
        """清理和规范化路径"""
        # 移除可能的危险字符
        path = path.replace('..', '')
        # 规范化路径分隔符
        path = path.replace('//', '/')
        # 确保路径不以/开头（相对路径）
        path = path.lstrip('/')
        return path
    
    @staticmethod
    def validate_file_content(content: str) -> bool:
        """验证文件内容是否安全"""
        # 检查文件大小
        if len(content.encode('utf-8')) > SecurityConfig.MAX_FILE_SIZE:
            return False
        
        # 检查是否包含可执行代码的危险模式
        dangerous_patterns = [
            'import os', 'import subprocess', 'import sys',
            'exec(', 'eval(', '__import__', 'compile(',
            'open(', 'file(', 'input(', 'raw_input('
        ]
        
        content_lower = content.lower()
        for pattern in dangerous_patterns:
            if pattern in content_lower:
                # 允许一些安全的使用场景
                if pattern == 'import os' and 'os.path' in content_lower:
                    continue
                return False
        
        return True

    @staticmethod
    def get_resource_limits() -> Dict:
        """获取资源限制配置"""
        return {
            'memory': SecurityConfig.DOCKER_SECURITY_CONFIG['memory_limit'],
            'cpu': SecurityConfig.DOCKER_SECURITY_CONFIG['cpu_limit'],
            'timeout': SecurityConfig.MAX_EXECUTION_TIME,
            'max_file_size': SecurityConfig.MAX_FILE_SIZE
        } 