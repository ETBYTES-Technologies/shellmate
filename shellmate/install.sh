#!/bin/bash
# E.T.O.S ShellMate - Installation Script for Termux

echo "=========================================="
echo "E.T.O.S ShellMate - Installation"
echo "=========================================="
echo ""

# Update packages
echo "[1/5] Updating Termux packages..."
pkg update -y && pkg upgrade -y

# Install required packages
echo "[2/5] Installing system dependencies..."
pkg install python termux-api -y

# Install Python packages
echo "[3/5] Installing Python packages..."
pip install rich requests pyfiglet speechrecognition pyperclip

# Create config directory
echo "[4/5] Setting up configuration..."
mkdir -p ~/.shellmate

# Done
echo "[5/5] Installation complete!"
echo ""
echo "=========================================="
echo "Next steps:"
echo "=========================================="
echo "1. Run: python shellmate.py"
echo "2. Go to Settings (option 6)"
echo "3. Configure your AI provider API keys:"
echo "   - Groq: https://console.groq.com"
echo "   - Gemini: https://aistudio.google.com"
echo "   - DeepSeek: https://platform.deepseek.com"
echo ""
echo "For voice features, install Termux:API from F-Droid"
echo "=========================================="
