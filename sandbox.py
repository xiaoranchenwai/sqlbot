import docker
import os
import tempfile
import shutil
import json
import time
import logging
from typing import Dict, Any, Optional
from pathlib import Path
from security_config import SecurityConfig


class SandboxManager:
    """Docker-based sandbox manager for safe file operations and code execution"""
    
    def __init__(self, 
                 image: str = "python:3.9-slim",
                 sandbox_dir: str = "sandbox",
                 memory_limit: str = "512m",
                 cpu_limit: str = "1.0",
                 timeout: int = 30):
        """
        Initialize sandbox manager
        
        Args:
            image: Docker image to use for sandbox
            memory_limit: Memory limit for container
            cpu_limit: CPU limit for container  
            timeout: Timeout for operations in seconds
        """
        self.client = docker.from_env()
        self.image = image
        self.memory_limit = memory_limit
        self.cpu_limit = cpu_limit
        self.timeout = timeout
        self.container = None
        self.sandbox_dir = sandbox_dir
        self.logger = logging.getLogger(__name__)
        
        # Ensure image is available
        self._pull_image()
        
    def _pull_image(self):
        """Pull the Docker image if not available locally"""
        try:
            self.client.images.get(self.image)
            self.logger.info(f"Image {self.image} already available")
        except docker.errors.ImageNotFound:
            self.logger.info(f"Pulling image {self.image}...")
            self.client.images.pull(self.image)
            self.logger.info(f"Image {self.image} pulled successfully")
    
    def start_sandbox(self) -> bool:
        """Start a new sandbox container"""
        try:
            # Create temporary directory for file sharing
            self.sandbox_dir = tempfile.mkdtemp(prefix="sandbox_")
            
            # Start container with security restrictions
            self.container = self.client.containers.run(
                self.image,
                command="sleep infinity",  # Keep container running
                detach=True,
                remove=False,  # We'll remove it manually
                mem_limit=self.memory_limit,
                cpu_period=100000,
                cpu_quota=int(float(self.cpu_limit) * 100000),
                volumes={
                    self.sandbox_dir: {
                        'bind': '/sandbox',
                        'mode': 'rw'
                    }
                },
                working_dir='/sandbox',
                network_mode='none',  # No network access
                cap_drop=['ALL'],  # Drop all capabilities
                cap_add=['CHOWN', 'SETUID', 'SETGID'],  # Only essential capabilities
                security_opt=['no-new-privileges:true'],  # Prevent privilege escalation
                read_only=False,  # Allow writes to /sandbox volume
                tmpfs={'/tmp': 'size=100m,noexec'},  # Limit /tmp and prevent execution
                environment={
                    'PYTHONPATH': '/sandbox',
                    'HOME': '/sandbox'
                }
            )
            
            # Wait for container to be ready
            time.sleep(1)
            self.logger.info(f"Sandbox container {self.container.id[:12]} started")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to start sandbox: {e}")
            self.cleanup()
            return False
    
    def stop_sandbox(self):
        """Stop and remove the sandbox container"""
        if self.container:
            try:
                self.container.stop(timeout=5)
                self.container.remove()
                self.logger.info("Sandbox container stopped and removed")
            except Exception as e:
                self.logger.error(f"Error stopping container: {e}")
            finally:
                self.container = None
    
    def cleanup(self):
        """Clean up sandbox resources"""
        self.stop_sandbox()
        
        if self.sandbox_dir and os.path.exists(self.sandbox_dir):
            try:
                shutil.rmtree(self.sandbox_dir)
                self.logger.info("Sandbox directory cleaned up")
            except Exception as e:
                self.logger.error(f"Error cleaning up sandbox directory: {e}")
            finally:
                self.sandbox_dir = None
    
    def execute_command(self, command: str, working_dir: str = "/sandbox") -> Dict[str, Any]:
        """
        Execute a command in the sandbox
        
        Args:
            command: Command to execute
            working_dir: Working directory for command execution
            
        Returns:
            Dict with stdout, stderr, and exit_code
        """
        if not self.container:
            return {"error": "Sandbox not started"}
        
        try:
            # Security check for command
            if not SecurityConfig.is_safe_command(command):
                return {"error": f"Unsafe command detected: {command}"}
            
            # Execute command with timeout
            result = self.container.exec_run(
                f"timeout {self.timeout}s bash -c 'cd {working_dir} && {command}'",
                stdout=True,
                stderr=True,
                stdin=False
            )
            
            return {
                "stdout": result.output.decode('utf-8', errors='ignore'),
                "stderr": "",
                "exit_code": result.exit_code
            }
            
        except Exception as e:
            return {"error": f"Command execution failed: {e}"}
    
    def create_file(self, file_path: str, content: str) -> Dict[str, Any]:
        """
        Create a file in the sandbox
        
        Args:
            file_path: Path to the file (relative to sandbox)
            content: File content
            
        Returns:
            Dict with success/error message
        """
        if not self.sandbox_dir:
            return {"error": "Sandbox not started"}
        
        try:
            # Security checks
            if not SecurityConfig.is_safe_filename(file_path):
                return {"error": f"Unsafe filename: {file_path}"}
            
            if not SecurityConfig.validate_file_content(content):
                return {"error": "File content contains unsafe patterns or is too large"}
            
            # Normalize the file path to prevent directory traversal
            safe_path = SecurityConfig.sanitize_path(file_path)
            full_path = os.path.join(self.sandbox_dir, safe_path)
            
            # Ensure the path is within sandbox directory
            if not full_path.startswith(self.sandbox_dir):
                return {"error": "Invalid file path - outside sandbox"}
            
            # Create directory if needed
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            
            # Write file
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return {"message": f"Successfully created file at {file_path}"}
            
        except Exception as e:
            return {"error": f"Failed to create file: {e}"}
    
    def read_file(self, file_path: str) -> Dict[str, Any]:
        """
        Read a file from the sandbox
        
        Args:
            file_path: Path to the file (relative to sandbox)
            
        Returns:
            Dict with file content or error
        """
        if not self.sandbox_dir:
            return {"error": "Sandbox not started"}
        
        try:
            # Normalize the file path
            safe_path = os.path.normpath(file_path).lstrip('/')
            full_path = os.path.join(self.sandbox_dir, safe_path)
            
            # Ensure the path is within sandbox directory
            if not full_path.startswith(self.sandbox_dir):
                return {"error": "Invalid file path - outside sandbox"}
            
            # Read file
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            return {"content": content}
            
        except Exception as e:
            return {"error": f"Failed to read file: {e}"}
    
    def replace_in_file(self, file_path: str, old_str: str, new_str: str) -> Dict[str, Any]:
        """
        Replace text in a file within the sandbox
        
        Args:
            file_path: Path to the file
            old_str: Text to replace
            new_str: Replacement text
            
        Returns:
            Dict with success/error message
        """
        # First read the file
        read_result = self.read_file(file_path)
        if "error" in read_result:
            return read_result
        
        try:
            content = read_result["content"]
            new_content = content.replace(old_str, new_str, 1)
            
            # Write back the modified content
            create_result = self.create_file(file_path, new_content)
            if "error" in create_result:
                return create_result
            
            return {"message": f"Successfully replaced '{old_str}' with '{new_str}' in {file_path}"}
            
        except Exception as e:
            return {"error": f"Failed to replace text: {e}"}
    
    def list_files(self, directory: str = ".") -> Dict[str, Any]:
        """
        List files in a directory within the sandbox
        
        Args:
            directory: Directory to list (relative to sandbox)
            
        Returns:
            Dict with file list or error
        """
        result = self.execute_command(f"find {directory} -type f 2>/dev/null | head -100")
        if "error" in result:
            return result
        
        files = [f.strip() for f in result["stdout"].split('\n') if f.strip()]
        return {"files": files}
    
    def __enter__(self):
        """Context manager entry"""
        if self.start_sandbox():
            return self
        else:
            raise RuntimeError("Failed to start sandbox")
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.cleanup()


# Global sandbox instance
_sandbox_instance: Optional[SandboxManager] = None

def get_sandbox() -> SandboxManager:
    """Get or create global sandbox instance"""
    global _sandbox_instance
    from ..langgraph_dashboard.langgraph_api.src.main import _sandbox_instance
    if _sandbox_instance is None:
        _sandbox_instance = SandboxManager()
    return _sandbox_instance

def ensure_sandbox_running() -> bool:
    """Ensure sandbox is running, start if necessary"""
    sandbox = get_sandbox()
    if sandbox.container is None:
        return sandbox.start_sandbox()
    return True 