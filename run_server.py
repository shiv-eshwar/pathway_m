#!/usr/bin/env python3
"""
Startup script for the Finance Ticks-to-Tactics MCP Server
"""

import subprocess
import sys
import os
import time
import signal
from pathlib import Path

def install_requirements():
    """Install required packages"""
    print("Installing requirements...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True, cwd="/app/finance_mcp")
        print("✅ Requirements installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install requirements: {e}")
        return False
    return True

def start_mcp_server():
    """Start the MCP server in the background"""
    print("Starting Pathway MCP server...")
    try:
        # Start the MCP server
        server_process = subprocess.Popen(
            [sys.executable, "pathway_mcp_server.py"],
            cwd="/app/finance_mcp",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Give it time to start
        time.sleep(5)
        
        # Check if it's still running
        if server_process.poll() is None:
            print("✅ MCP server started successfully (PID: {})".format(server_process.pid))
            return server_process
        else:
            stdout, stderr = server_process.communicate()
            print(f"❌ MCP server failed to start")
            print(f"stdout: {stdout.decode()}")
            print(f"stderr: {stderr.decode()}")
            return None
            
    except Exception as e:
        print(f"❌ Error starting MCP server: {e}")
        return None

def start_streamlit():
    """Start the Streamlit frontend"""
    print("Starting Streamlit frontend...")
    try:
        # Start Streamlit
        streamlit_process = subprocess.Popen(
            [sys.executable, "-m", "streamlit", "run", "streamlit_app.py", "--server.port", "8501", "--server.address", "0.0.0.0"],
            cwd="/app/finance_mcp"
        )
        
        print("✅ Streamlit frontend started on http://localhost:8501")
        return streamlit_process
        
    except Exception as e:
        print(f"❌ Error starting Streamlit: {e}")
        return None

def test_mcp_server():
    """Test the MCP server with the client"""
    print("Testing MCP server...")
    try:
        result = subprocess.run(
            [sys.executable, "mcp_client.py"],
            cwd="/app/finance_mcp",
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            print("✅ MCP server test completed successfully")
            return True
        else:
            print(f"❌ MCP server test failed: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print("⚠️  MCP server test timed out (server might still be starting)")
        return True
    except Exception as e:
        print(f"❌ Error testing MCP server: {e}")
        return False

def main():
    """Main startup routine"""
    print("=== Finance Ticks-to-Tactics System Startup ===\n")
    
    # Change to the finance_mcp directory
    os.chdir("/app/finance_mcp")
    
    # Install requirements
    if not install_requirements():
        sys.exit(1)
    
    print()
    
    # Start MCP server
    server_process = start_mcp_server()
    if not server_process:
        print("Failed to start MCP server. Exiting.")
        sys.exit(1)
    
    print()
    
    # Test MCP server
    test_mcp_server()
    
    print()
    
    # Start Streamlit frontend
    streamlit_process = start_streamlit()
    if not streamlit_process:
        print("Failed to start Streamlit frontend")
        if server_process:
            server_process.terminate()
        sys.exit(1)
    
    print("\n" + "="*60)
    print("🎉 Finance Ticks-to-Tactics System Started Successfully!")
    print("="*60)
    print(f"📊 Streamlit Dashboard: http://localhost:8501")
    print(f"🔧 MCP Server: http://localhost:8123/mcp/")
    print(f"📋 Server PID: {server_process.pid}")
    print(f"🖥️  Frontend PID: {streamlit_process.pid}")
    print("="*60)
    print("Press Ctrl+C to stop all services")
    
    def signal_handler(signum, frame):
        print("\n\n🛑 Shutting down services...")
        if streamlit_process:
            print("Stopping Streamlit...")
            streamlit_process.terminate()
        if server_process:
            print("Stopping MCP server...")
            server_process.terminate()
        print("✅ All services stopped")
        sys.exit(0)
    
    # Set up signal handler for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Wait for processes
        while True:
            # Check if processes are still running
            if server_process.poll() is not None:
                print("❌ MCP server process died")
                break
            if streamlit_process.poll() is not None:
                print("❌ Streamlit process died")
                break
                
            time.sleep(5)
    except KeyboardInterrupt:
        signal_handler(None, None)

if __name__ == "__main__":
    main()