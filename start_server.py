#!/usr/bin/env python3
"""
Quick test to verify the API works.
This will start the server temporarily and test it.
"""
import subprocess
import time
import requests
import sys

def test_server():
    print("Starting server...")
    
    # Start server in background
    proc = subprocess.Popen(
        ["uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd="/Users/barmate_lakshya/resume-improver"
    )
    
    # Wait for server to start
    print("Waiting for server to start...")
    time.sleep(5)
    
    try:
        # Test root endpoint
        response = requests.get("http://127.0.0.1:8000/")
        print(f"\n✓ Server is running!")
        print(f"Response: {response.json()}")
        print(f"\nOpen in browser: http://127.0.0.1:8000/docs")
        print("\nPress Ctrl+C to stop the server...")
        
        # Keep running
        proc.wait()
        
    except requests.exceptions.ConnectionError:
        print("\n✗ Server failed to start")
        print("\nTry running manually:")
        print("  cd /Users/barmate_lakshya/resume-improver")
        print("  source venv/bin/activate")
        print("  uvicorn main:app --reload")
        proc.terminate()
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nStopping server...")
        proc.terminate()
        proc.wait()
        print("Server stopped.")

if __name__ == "__main__":
    test_server()
