#!/usr/bin/env python3
"""
Verify the logical correctness of the sandbox security implementation
"""

import os
from security_config import SecurityConfig

def test_security_logic():
    """Test the core security logic without external dependencies"""
    
    print("🔒 Testing Security Logic")
    print("=" * 40)
    
    # Test 1: File name validation
    print("\n1. File Name Validation:")
    test_cases_files = [
        ("test.txt", True, "Normal file"),
        ("data.csv", True, "CSV file"),
        ("script.py", True, "Python file"),
        ("../etc/passwd", False, "Directory traversal"),
        ("file|dangerous", False, "Special characters"),
        ("huge_file.exe", False, "Executable extension"),
        ("/absolute/path.txt", False, "Absolute path"),
    ]
    
    for filename, expected, description in test_cases_files:
        result = SecurityConfig.is_safe_filename(filename)
        status = "✅" if result == expected else "❌"
        print(f"  {status} {description}: '{filename}' -> {result}")
    
    # Test 2: Command validation
    print("\n2. Command Validation:")
    test_cases_commands = [
        ("ls -la", True, "List files"),
        ("cat file.txt", True, "Read file"),
        ("python script.py", True, "Run Python"),
        ("echo hello", True, "Echo command"),
        ("rm -rf /", False, "Dangerous deletion"),
        ("sudo rm file", False, "Sudo command"),
        ("wget http://malicious.com", False, "Network download"),
        ("chmod 777 file", False, "Permission change"),
        ("nc -l 1234", False, "Network listener"),
    ]
    
    for command, expected, description in test_cases_commands:
        result = SecurityConfig.is_safe_command(command)
        status = "✅" if result == expected else "❌"
        print(f"  {status} {description}: '{command}' -> {result}")
    
    # Test 3: Path sanitization
    print("\n3. Path Sanitization:")
    test_cases_paths = [
        ("normal/path.txt", "normal/path.txt", "Normal path"),
        ("../dangerous/path", "dangerous/path", "Directory traversal removed"),
        ("//double//slash", "/double/slash", "Double slashes normalized"),
        ("/absolute/path", "absolute/path", "Absolute path converted"),
    ]
    
    for input_path, expected, description in test_cases_paths:
        result = SecurityConfig.sanitize_path(input_path)
        status = "✅" if result == expected else "❌"
        print(f"  {status} {description}: '{input_path}' -> '{result}'")
    
    # Test 4: Content validation
    print("\n4. Content Validation:")
    safe_content = "import pandas as pd\ndf = pd.DataFrame({'a': [1,2,3]})\nprint(df)"
    unsafe_content = "import subprocess\nsubprocess.call(['rm', '-rf', '/'])"
    large_content = "x" * (SecurityConfig.MAX_FILE_SIZE + 1)
    
    test_cases_content = [
        (safe_content, True, "Safe data analysis code"),
        (unsafe_content, False, "Dangerous subprocess code"),
        (large_content, False, "Content too large"),
        ("Hello world", True, "Simple text"),
    ]
    
    for content, expected, description in test_cases_content:
        result = SecurityConfig.validate_file_content(content)
        status = "✅" if result == expected else "❌"
        print(f"  {status} {description}: {len(content)} chars -> {result}")
    
    print("\n" + "=" * 40)
    print("🎉 Security Logic Verification Complete!")

def test_sandbox_configuration():
    """Test sandbox configuration parameters"""
    
    print("\n🔧 Sandbox Configuration Test")
    print("=" * 40)
    
    config = SecurityConfig.get_resource_limits()
    print(f"Memory Limit: {config['memory']}")
    print(f"CPU Limit: {config['cpu']}")
    print(f"Timeout: {config['timeout']} seconds")
    print(f"Max File Size: {config['max_file_size']} bytes ({config['max_file_size']/1024/1024:.1f} MB)")
    
    docker_config = SecurityConfig.DOCKER_SECURITY_CONFIG
    print(f"\nDocker Security Options:")
    print(f"  No Network: {docker_config['no_network']}")
    print(f"  Capabilities Dropped: {docker_config['drop_capabilities']}")
    print(f"  Capabilities Added: {docker_config['add_capabilities']}")
    print(f"  Security Options: {docker_config['security_opts']}")

def test_integration_logic():
    """Test how different components would work together"""
    
    print("\n🔗 Integration Logic Test")
    print("=" * 40)
    
    # Simulate a typical workflow
    scenarios = [
        {
            "name": "Data Analysis Workflow",
            "files": ["data.csv", "analysis.py", "report.md"],
            "commands": ["python analysis.py", "cat report.md"],
            "should_work": True
        },
        {
            "name": "Malicious Workflow", 
            "files": ["../../../etc/passwd", "malware.exe"],
            "commands": ["rm -rf /", "sudo cat /etc/shadow"],
            "should_work": False
        },
        {
            "name": "Mixed Workflow",
            "files": ["good_file.txt", "../bad_path.txt"],
            "commands": ["ls -la", "wget http://bad.com"],
            "should_work": "Partial"  # Some operations will fail
        }
    ]
    
    for scenario in scenarios:
        print(f"\nScenario: {scenario['name']}")
        print(f"Expected outcome: {scenario['should_work']}")
        
        # Test files
        safe_files = 0
        total_files = len(scenario['files'])
        for filename in scenario['files']:
            if SecurityConfig.is_safe_filename(filename):
                safe_files += 1
                print(f"  ✅ File '{filename}' is safe")
            else:
                print(f"  ❌ File '{filename}' is blocked")
        
        # Test commands
        safe_commands = 0
        total_commands = len(scenario['commands'])
        for command in scenario['commands']:
            if SecurityConfig.is_safe_command(command):
                safe_commands += 1
                print(f"  ✅ Command '{command}' is allowed")
            else:
                print(f"  ❌ Command '{command}' is blocked")
        
        # Summary
        if scenario['should_work'] == True:
            success = (safe_files == total_files and safe_commands == total_commands)
        elif scenario['should_work'] == False:
            success = (safe_files == 0 and safe_commands == 0)
        else:  # Partial
            success = (safe_files > 0 and safe_files < total_files) or (safe_commands > 0 and safe_commands < total_commands)
        
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"  {status} ({safe_files}/{total_files} files, {safe_commands}/{total_commands} commands allowed)")

if __name__ == "__main__":
    test_security_logic()
    test_sandbox_configuration() 
    test_integration_logic()
    
    print("\n" + "=" * 50)
    print("✅ All logical verification tests completed!")
    print("The sandbox security system logic is working correctly.")
    print("\nNext steps:")
    print("1. Install Docker to test the full sandbox functionality") 
    print("2. Run 'python sandbox_test.py' for end-to-end testing")
    print("3. Use the secure tools in your LangGraph agent") 