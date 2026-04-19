#!/usr/bin/env python3
"""
Main script to run the complete Road Irregularity Detection System
"""
import sys
import subprocess
import webbrowser
import time
from pathlib import Path


def kill_port_8000():
    """Kill any process listening on port 8000 to avoid 'Address already in use' errors"""
    try:
        # Use lsof to find PID and kill it
        cmd = "lsof -i :8000 -t | xargs kill -9 2>/dev/null"
        subprocess.run(cmd, shell=True)
        return True
    except:
        return False


def check_dependencies():
    """Check if required packages are installed"""
    print("Checking dependencies...")
    try:
        import fastapi
        import uvicorn
        import ultralytics
        import cv2
        print("✅ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependencies: {e}")
        print("\nPlease install dependencies:")
        print("  pip install -r requirements.txt")
        return False


def start_api_server():
    """Start the FastAPI backend server using the run_app.py entry point"""
    print("\n" + "=" * 60)
    print("🚀 Starting API Server (v2 Production Mode)...")
    print("=" * 60)
    
    # Pre-emptively kill any existing server on port 8000
    kill_port_8000()
    
    # Use the new run_app.py entry point which handles sys.path correctly
    api_entry = Path(__file__).parent / "run_app.py"
    
    if not api_entry.exists():
        print("❌ Entry point run_app.py not found. Attempting to fall back to direct launch...")
        api_entry = Path(__file__).parent / "src" / "api" / "main.py"

    try:
        # Start the process. run_app.py will start uvicorn.
        process = subprocess.Popen(
            [sys.executable, str(api_entry)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Wait for server to start and load model
        print("⏳ Waiting for model to load and server to start...")
        time.sleep(5) 
        
        if process.poll() is None:
            print("✅ API Server is running at http://localhost:8000")
            print("📖 API Documentation: http://localhost:8000/docs")
            return process
        else:
            stdout, stderr = process.communicate()
            print("❌ Failed to start API server")
            if stderr:
                print(f"Error details:\n{stderr}")
            return None
            
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        return None


def open_dashboard():
    """Open the dashboard in default browser"""
    print("\n" + "=" * 60)
    print("🌐 Opening Dashboard...")
    print("=" * 60)
    
    # Path should be relative to project root, not scripts directory
    dashboard_path = Path(__file__).parent.parent / "dashboard" / "index.html"
    
    if dashboard_path.exists():
        webbrowser.open(f"file://{dashboard_path.absolute()}")
        print("✅ Dashboard opened in your browser")
        print(f"📍 Dashboard location: {dashboard_path}")
    else:
        print("❌ Dashboard not found")
        print(f"   Expected at: {dashboard_path}")
        print(f"   File exists: {dashboard_path.exists()}")


def print_menu():
    """Print the main menu"""
    print("\n" + "=" * 60)
    print("🚁 ROAD IRREGULARITY DETECTION SYSTEM")
    print("=" * 60)
    print("\n📋 What would you like to do?\n")
    print("1. Start Complete System (API + Dashboard)")
    print("2. Start API Server Only")
    print("3. Open Dashboard Only")
    print("4. Run Test Detection")
    print("5. Test Image Detection Example")
    print("6. Check System Status")
    print("7. Exit")
    print("\n" + "=" * 60)


def run_test_detection():
    """Run test detection script"""
    print("\n" + "=" * 60)
    print("🧪 Running Test Detection...")
    print("=" * 60)
    
    test_script = Path(__file__).parent.parent / "examples" / "test_detection.py"
    
    if not test_script.exists():
        print(f"❌ Test script not found at: {test_script}")
        return
    
    try:
        subprocess.run([sys.executable, str(test_script)])
    except Exception as e:
        print(f"❌ Error running test: {e}")


def run_image_detection_example():
    """Run image detection example"""
    print("\n" + "=" * 60)
    print("📸 Running Image Detection Example...")
    print("=" * 60)
    
    example_script = Path(__file__).parent.parent / "examples" / "test_image_detection.py"
    
    if not example_script.exists():
        print(f"❌ Example script not found at: {example_script}")
        return
    
    try:
        subprocess.run([sys.executable, str(example_script)])
    except Exception as e:
        print(f"❌ Error running example: {e}")


def check_system_status():
    """Check system status"""
    print("\n" + "=" * 60)
    print("🔍 System Status Check")
    print("=" * 60)
    
    # Check Python version
    print(f"\n✅ Python version: {sys.version}")
    
    # Check dependencies
    print("\n📦 Checking dependencies:")
    packages = [
        'ultralytics', 'torch', 'cv2', 'fastapi', 
        'uvicorn', 'numpy', 'PIL'
    ]
    
    for package in packages:
        try:
            __import__(package)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} - NOT INSTALLED")
    
    # Check directories
    print("\n📁 Checking directories:")
    dirs = ['src', 'models', 'data', 'results', 'dashboard', 'examples', 'storage']
    for dir_name in dirs:
        dir_path = Path(__file__).parent.parent / dir_name  # Go up to project root
        if dir_path.exists():
            print(f"  ✅ {dir_name}/")
        else:
            print(f"  ❌ {dir_name}/ - NOT FOUND")
    
    # Check files
    print("\n📄 Checking key files:")
    files = [
        'requirements.txt',
        '.env',
        'scripts/run_app.py',
        'src/pipeline.py',
        'src/api/main.py',
        'src/storage/db.py',
        'dashboard/index.html'
    ]
    for file_name in files:
        file_path = Path(__file__).parent.parent / file_name  # Go up to project root
        if file_path.exists():
            print(f"  ✅ {file_name}")
        else:
            print(f"  ❌ {file_name} - NOT FOUND")
    
    print("\n" + "=" * 60)


def main():
    """Main function"""
    # Check dependencies first
    if not check_dependencies():
        return
    
    while True:
        print_menu()
        choice = input("\nEnter your choice (1-7): ").strip()
        
        if choice == '1':
            # Start complete system
            api_process = start_api_server()
            if api_process:
                time.sleep(2)
                open_dashboard()
                
                print("\n" + "=" * 60)
                print("✅ System is running!")
                print("=" * 60)
                print("\n📝 Instructions:")
                print("  1. Use the dashboard to upload images")
                print("  2. View detections on the map")
                print("  3. Check API docs at http://localhost:8000/docs")
                print("\n⚠️  Press Ctrl+C to stop the server")
                
                try:
                    # Keep running
                    api_process.wait()
                except KeyboardInterrupt:
                    print("\n\n🛑 Shutting down...")
                    api_process.terminate()
                    print("✅ Server stopped")
        
        elif choice == '2':
            # Start API only
            api_process = start_api_server()
            if api_process:
                print("\n⚠️  Press Ctrl+C to stop the server")
                try:
                    api_process.wait()
                except KeyboardInterrupt:
                    print("\n\n🛑 Shutting down...")
                    api_process.terminate()
                    print("✅ Server stopped")
        
        elif choice == '3':
            # Open dashboard only
            open_dashboard()
            print("\n⚠️  Make sure the API server is running!")
        
        elif choice == '4':
            # Run test
            run_test_detection()
        
        elif choice == '5':
            # Run image detection example
            run_image_detection_example()
        
        elif choice == '6':
            # Check status
            check_system_status()
        
        elif choice == '7':
            # Exit
            print("\n👋 Goodbye!")
            break
        
        else:
            print("\n❌ Invalid choice. Please try again.")
        
        input("\nPress Enter to continue...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
