"""
NOSIKE Setup Script
Helps you get started quickly
"""

import os
import sys
import subprocess
from pathlib import Path

def print_banner():
    print("""
███╗   ██╗ ██████╗ ███████╗██╗██╗  ██╗███████╗
████╗  ██║██╔═══██╗██╔════╝██║██║ ██╔╝██╔════╝
██╔██╗ ██║██║   ██║███████╗██║█████╔╝ █████╗
██║╚██╗██║██║   ██║╚════██║██║██╔═██╗ ██╔══╝
██║ ╚████║╚██████╔╝███████║██║██║  ██╗███████╗
╚═╝  ╚═══╝ ╚═════╝ ╚══════╝╚═╝╚═╝  ╚═╝╚══════╝

⚡ NOSIKE Setup — Let's get you started!
""")

def check_python_version():
    """Ensure Python 3.8+"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ required")
        sys.exit(1)
    print(f"✅ Python {version.major}.{version.minor}.{version.micro}")

def install_dependencies():
    """Install Python packages"""
    print("\n📦 Installing dependencies...")
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
    print("✅ Dependencies installed")

def check_ollama():
    """Check if Ollama is installed"""
    print("\n🤖 Checking for Ollama...")
    result = subprocess.run(["which", "ollama"], capture_output=True)
    if result.returncode == 0:
        print("✅ Ollama found")
        # Try to pull the model
        print("📥 Pulling llama3.1 model (this may take a few minutes)...")
        subprocess.run(["ollama", "pull", "llama3.1"])
        print("✅ Model ready")
    else:
        print("⚠️  Ollama not found")
        print("   Install from: https://ollama.ai")
        print("   After installing, run: ollama pull llama3.1")

def setup_env():
    """Create .env file if it doesn't exist"""
    env_file = Path(".env")
    if env_file.exists():
        print("\n✅ .env file already exists")
    else:
        print("\n📝 Creating .env file...")
        subprocess.run(["cp", ".env.example", ".env"])
        print("✅ .env created")
        print("\n⚠️  IMPORTANT: Edit .env and add your API keys:")
        print("   - PEXELS_API_KEY (get free at https://www.pexels.com/api/)")
        print("   - Optional: TikTok API credentials for auto-posting")

def install_ffmpeg():
    """Check for FFmpeg"""
    print("\n🎬 Checking for FFmpeg...")
    result = subprocess.run(["which", "ffmpeg"], capture_output=True)
    if result.returncode == 0:
        print("✅ FFmpeg found")
    else:
        print("⚠️  FFmpeg not found")
        print("   Install it:")
        print("   - macOS: brew install ffmpeg")
        print("   - Ubuntu/Debian: sudo apt install ffmpeg")
        print("   - Windows: Download from https://ffmpeg.org")

def main():
    print_banner()

    check_python_version()
    install_dependencies()
    check_ollama()
    setup_env()
    install_ffmpeg()

    print("\n" + "="*60)
    print("🎉 Setup complete!")
    print("="*60)
    print("\nNext steps:")
    print("1. Edit .env and add your Pexels API key")
    print("2. (Optional) Add TikTok API credentials for auto-posting")
    print("3. Run: python main.py")
    print("\nFor automated scheduling:")
    print("   python main.py --schedule")
    print("\nFor stats:")
    print("   python main.py --stats")
    print("\n⚡ Ready to create viral Bible story content!")

if __name__ == "__main__":
    main()
