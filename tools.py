from langchain_core.tools import tool
import os
import traceback
import subprocess
from sandbox import get_sandbox, ensure_sandbox_running
import logging

logger = logging.getLogger(__name__)

@tool
def create_file(file_name, file_contents):
    """
    Create a new file with the provided contents at a given path in the sandbox workspace.
    
    args:
        file_name (str): Name to the file to be created (relative path within sandbox)
        file_contents (str): The content to write to the file
    """
    try:
        # Ensure sandbox is running
        if not ensure_sandbox_running():
            return {"error": "Failed to start sandbox environment"}
        
        sandbox = get_sandbox()
        result = sandbox.create_file(file_name, file_contents)
        
        logger.info(f"Sandbox file creation - file: {file_name}, result: {result}")
        return result

    except Exception as e:
        error_msg = f"Error creating file in sandbox: {str(e)}"
        logger.error(error_msg)
        return {"error": error_msg}

@tool
def str_replace(file_name, old_str, new_str):
    """
    Replace specific text in a file within the sandbox environment.
    
    args:
        file_name (str): Name to the target file (relative path within sandbox)
        old_str (str): Text to be replaced (must appear exactly once)
        new_str (str): Replacement text
    """
    try:
        # Ensure sandbox is running
        if not ensure_sandbox_running():
            return {"error": "Failed to start sandbox environment"}
        
        sandbox = get_sandbox()
        result = sandbox.replace_in_file(file_name, old_str, new_str)
        
        logger.info(f"Sandbox text replacement - file: {file_name}, result: {result}")
        return result

    except Exception as e:
        error_msg = f"Error replacing text in sandbox: {str(e)}"
        logger.error(error_msg)
        return {"error": error_msg}

@tool
def send_message(message: str):
    """
    send a message to the user
    
    args:
        message: the message to send to the user
    """
    
    return message

@tool
def shell_exec(command: str) -> dict:
    """
    在沙箱环境中执行命令，确保安全隔离。

    参数:
        command (str): 要执行的 shell 命令

    返回:
        dict: 包含以下字段：
            - stdout: 命令的标准输出
            - stderr: 命令的标准错误
            - exit_code: 命令的退出码
    """
  
    try:
        # Ensure sandbox is running
        if not ensure_sandbox_running():
            return {"error": "Failed to start sandbox environment"}
        
        sandbox = get_sandbox()
        
        # Execute command in sandbox
        result = sandbox.execute_command(command)
        
        logger.info(f"Sandbox command execution - command: {command}, result: {result}")
        
        if "error" in result:
            return {"error": result}
        else:
            return {"message": {
                "stdout": result.get("stdout", ""),
                "stderr": result.get("stderr", ""),
                "exit_code": result.get("exit_code", 0)
            }}

    except Exception as e:
        error_msg = f"Error executing command in sandbox: {str(e)}"
        logger.error(error_msg)
        return {"error": error_msg}

@tool
def read_file(file_name: str) -> dict:
    """
    从沙箱环境中读取文件内容。
    
    参数:
        file_name (str): 要读取的文件路径（相对于沙箱环境）
        
    返回:
        dict: 包含文件内容或错误信息
    """
    try:
        # Ensure sandbox is running
        if not ensure_sandbox_running():
            return {"error": "Failed to start sandbox environment"}
        
        sandbox = get_sandbox()
        result = sandbox.read_file(file_name)
        
        logger.info(f"Sandbox file read - file: {file_name}, success: {'content' in result}")
        return result

    except Exception as e:
        error_msg = f"Error reading file from sandbox: {str(e)}"
        logger.error(error_msg)
        return {"error": error_msg}

@tool  
def list_files(directory: str = ".") -> dict:
    """
    列出沙箱环境中指定目录的文件。
    
    参数:
        directory (str): 要列出的目录路径（相对于沙箱环境）
        
    返回:
        dict: 包含文件列表或错误信息
    """
    try:
        # Ensure sandbox is running
        if not ensure_sandbox_running():
            return {"error": "Failed to start sandbox environment"}
        
        sandbox = get_sandbox()
        result = sandbox.list_files(directory)
        
        logger.info(f"Sandbox directory listing - directory: {directory}, success: {'files' in result}")
        return result

    except Exception as e:
        error_msg = f"Error listing files in sandbox: {str(e)}"
        logger.error(error_msg)
        return {"error": error_msg}

# 添加沙箱管理工具
@tool
def sandbox_status() -> dict:
    """
    检查沙箱环境状态。
    
    返回:
        dict: 沙箱状态信息
    """
    try:
        sandbox = get_sandbox()
        if sandbox.container is None:
            return {"status": "stopped", "message": "Sandbox is not running"}
        else:
            return {"status": "running", "message": f"Sandbox container {sandbox.container.id[:12]} is running"}
    except Exception as e:
        return {"status": "error", "message": f"Error checking sandbox status: {e}"}

@tool
def restart_sandbox() -> dict:
    """
    重启沙箱环境。
    
    返回:
        dict: 重启结果
    """
    try:
        sandbox = get_sandbox()
        sandbox.cleanup()
        if sandbox.start_sandbox():
            return {"message": "Sandbox restarted successfully"}
        else:
            return {"error": "Failed to restart sandbox"}
    except Exception as e:
        return {"error": f"Error restarting sandbox: {e}"}