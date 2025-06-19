#!/usr/bin/env python3
"""
Test script for sandbox functionality
"""

import logging
from sandbox import SandboxManager
from security_config import SecurityConfig

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_sandbox_basic_operations():
    """Test basic sandbox operations"""
    print("Testing basic sandbox operations...")
    
    try:
        with SandboxManager() as sandbox:
            # Test 1: Create a simple file
            print("\n1. Testing file creation...")
            result = sandbox.create_file("test.txt", "Hello, Sandbox!")
            print(f"Create file result: {result}")
            
            # Test 2: Read the file
            print("\n2. Testing file reading...")
            result = sandbox.read_file("test.txt")
            print(f"Read file result: {result}")
            
            # Test 3: Execute a safe command
            print("\n3. Testing safe command execution...")
            result = sandbox.execute_command("ls -la")
            print(f"Command result: {result}")
            
            # Test 4: Test file replacement
            print("\n4. Testing file text replacement...")
            result = sandbox.replace_in_file("test.txt", "Hello", "Hi")
            print(f"Replace result: {result}")
            
            # Test 5: Read modified file
            print("\n5. Reading modified file...")
            result = sandbox.read_file("test.txt")
            print(f"Modified file content: {result}")
            
            print("\n✅ Basic operations test completed successfully!")
            
    except Exception as e:
        print(f"❌ Test failed: {e}")

def test_security_features():
    """Test security features"""
    print("\nTesting security features...")
    
    try:
        with SandboxManager() as sandbox:
            # Test 1: Unsafe filename
            print("\n1. Testing unsafe filename protection...")
            result = sandbox.create_file("../../../etc/passwd", "malicious content")
            print(f"Unsafe filename result: {result}")
            
            # Test 2: Unsafe command
            print("\n2. Testing unsafe command protection...")
            result = sandbox.execute_command("rm -rf /")
            print(f"Unsafe command result: {result}")
            
            # Test 3: Large file protection
            print("\n3. Testing large file protection...")
            large_content = "x" * (SecurityConfig.MAX_FILE_SIZE + 1)
            result = sandbox.create_file("large.txt", large_content)
            print(f"Large file result: {result}")
            
            print("\n✅ Security features test completed successfully!")
            
    except Exception as e:
        print(f"❌ Security test failed: {e}")

def test_python_execution():
    """Test Python code execution in sandbox"""
    print("\nTesting Python code execution...")
    
    try:
        with SandboxManager() as sandbox:
            # Test 1: Create a Python script
            python_code = """
import pandas as pd
import numpy as np

# Create some test data
data = {'A': [1, 2, 3, 4, 5], 'B': [10, 20, 30, 40, 50]}
df = pd.DataFrame(data)

print("DataFrame created:")
print(df)

print("\\nDataFrame statistics:")
print(df.describe())

# Save to CSV
df.to_csv('test_data.csv', index=False)
print("\\nData saved to test_data.csv")
"""
            
            print("\n1. Creating Python script...")
            result = sandbox.create_file("test_analysis.py", python_code)
            print(f"Script creation result: {result}")
            
            # Test 2: Execute Python script
            print("\n2. Executing Python script...")
            result = sandbox.execute_command("python test_analysis.py")
            print(f"Execution result: {result}")
            
            # Test 3: Check created files
            print("\n3. Listing created files...")
            result = sandbox.list_files(".")
            print(f"Files in sandbox: {result}")
            
            # Test 4: Read generated CSV
            print("\n4. Reading generated CSV...")
            result = sandbox.read_file("test_data.csv")
            print(f"CSV content: {result}")
            
            print("\n✅ Python execution test completed successfully!")
            
    except Exception as e:
        print(f"❌ Python execution test failed: {e}")

if __name__ == "__main__":
    print("🔒 Sandbox Security Test Suite")
    print("=" * 50)
    
    # Run all tests
    test_sandbox_basic_operations()
    test_security_features()
    test_python_execution()
    
    print("\n" + "=" * 50)
    print("🎉 All tests completed!")
    print("\nNote: Make sure Docker is running and you have permission to create containers.") 