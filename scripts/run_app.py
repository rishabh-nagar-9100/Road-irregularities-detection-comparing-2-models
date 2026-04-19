"""
ADFRTOD — Main Entry Point
Sets up environment and runs the FastAPI server.
"""
import os
import sys
from pathlib import Path
import uvicorn
from dotenv import load_dotenv

# Add src to python path to resolve modules correctly
root_dir = Path(__file__).parent
src_dir = root_dir / "src"
sys.path.insert(0, str(src_dir))

# Load configuration
load_dotenv()

# Disable PyTorch 2.6+ strict weight loading check
os.environ["TORCH_LOAD_WEIGHTS_ONLY"] = "0"

from config import API_HOST, API_PORT, LOG_LEVEL

if __name__ == "__main__":
    print(f"Starting ADFRTOD System...")
    print(f"Host: {API_HOST} | Port: {API_PORT}")
    
    # Run uvicorn pointing to the main app object in src/api/main.py
    uvicorn.run(
        "api.main:app",
        host=API_HOST,
        port=API_PORT,
        log_level=LOG_LEVEL.lower(),
        reload=True  # Useful for development
    )
