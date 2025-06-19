# LangGraph Agent with Sandbox Security

A secure LangGraph-based agent system for data analysis and reporting with Docker sandbox isolation.

## 🔒 Security Features

This version includes comprehensive security improvements:

- **Docker Sandbox**: All file operations and code execution run in isolated Docker containers
- **Command Filtering**: Whitelist-based command validation prevents dangerous operations
- **File System Protection**: Path traversal prevention and file type restrictions
- **Resource Limits**: Memory, CPU, and execution time constraints
- **Network Isolation**: Sandbox containers have no network access
- **Capability Dropping**: Containers run with minimal privileges

## 📁 Project Structure

```
├── sandbox.py           # Docker-based sandbox manager
├── security_config.py   # Security policies and validation
├── tools.py            # Secure tool implementations
├── nodes.py            # Graph nodes with sandbox integration
├── graph.py            # LangGraph workflow definition
├── state.py            # State management
├── prompts.py          # Prompt templates
├── Dockerfile.sandbox  # Custom sandbox image
├── requirements.txt    # Dependencies
└── sandbox_test.py     # Security testing suite
```

## 🚀 Installation

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Install Docker** (required for sandbox):
   - [Docker Desktop](https://www.docker.com/products/docker-desktop/) for Windows/Mac
   - Docker Engine for Linux

3. **Build Sandbox Image** (optional, will auto-pull if not present):
   ```bash
   docker build -f Dockerfile.sandbox -t langgraph-sandbox:latest .
   ```

## 🧪 Testing

Run the security test suite to verify sandbox functionality:

```bash
python sandbox_test.py
```

## 💻 Usage

```python
from graph import graph

# The agent now runs all operations in a secure sandbox
inputs = {
    "user_message": "根据所给文件夹中的数据生成数据分析报告，文件夹路径为/sandbox/data",
    "plan": None,
    "observations": [], 
    "final_report": ""
}

result = graph.invoke(inputs, {"recursion_limit": 100})
```

## 🛡️ Security Improvements

### Before (Dangerous)
- Direct file system access
- Unrestricted command execution
- No resource limits
- Host system exposure

### After (Secure)
- Isolated Docker containers
- Command whitelist validation
- Memory/CPU/time limits
- Complete host isolation

## 🔧 Configuration

Security settings can be customized in `security_config.py`:

- File size limits
- Allowed file extensions
- Command whitelist/blacklist
- Resource constraints

## 🏗️ Architecture Flow

```mermaid
graph TD
    START --> data_header_analysis_node
    data_header_analysis_node --> create_planner_node
    create_planner_node --> execute_node
    execute_node --> update_planner_node
    update_planner_node --> all_completed{All Steps Completed?}
    all_completed -- YES --> report_node
    all_completed -- NO --> execute_node
    report_node --> END
    
    subgraph "Sandbox Layer"
        SB[Docker Container]
        SF[Secure File Operations]
        SC[Safe Command Execution]
        SB --> SF
        SB --> SC
    end
    
    execute_node --> SB
    data_header_analysis_node --> SB
    report_node --> SB
```

## ⚠️ Important Notes

1. **Docker Required**: The sandbox system requires Docker to be installed and running
2. **Performance**: Sandbox operations have some overhead compared to direct execution
3. **File Paths**: All file operations now use sandbox-relative paths
4. **Network**: Sandbox containers have no network access by design

## 🆘 Troubleshooting

- **Docker not found**: Install Docker and ensure it's running
- **Permission denied**: Check Docker permissions for your user
- **Container timeout**: Increase timeout in `SecurityConfig.MAX_EXECUTION_TIME`

## 🔧 Available Tools

The agent now provides secure versions of these tools:

- `create_file`: Create files in sandbox
- `read_file`: Read files from sandbox
- `str_replace`: Replace text in sandbox files
- `shell_exec`: Execute commands in sandbox
- `list_files`: List sandbox directory contents
- `sandbox_status`: Check sandbox health
- `restart_sandbox`: Restart sandbox environment