# E.T.O.S ShellMate - AI Terminal Assistant for Termux

**The ultimate AI-powered terminal assistant for Android's Termux**

## Overview

E.T.O.S ShellMate combines the power of multiple AI APIs (Groq, Gemini, DeepSeek) with deep Termux integration, voice control, and a stunning Rich-powered UI. It's your personal developer assistant that runs right on your Android device.

## Features

### AI Assistant
- Multi-provider support (Groq, Gemini, DeepSeek)
- Automatic provider fallback
- Voice input and text-to-speech output
- Natural language command conversion

### Development Tools
- Code generation (Python, JavaScript, Go, Rust, Java, C/C++, HTML/CSS)
- Project scaffolding with proper structure
- Intelligent debugging with auto-fix suggestions
- Code review for bugs, security, and performance

### System Integration
- Smart file management with duplicate detection
- Git assistant with commit message generation
- Package management (pkg, pip, npm, cargo)
- System diagnostics and monitoring

### Beautiful UI
- Rich-powered two-column output layout
- Animated neon banner
- Multiple color themes
- Syntax-highlighted code display

## Installation

### 1. Install Termux
Download Termux from F-Droid (recommended) or Google Play:
- F-Droid: https://f-droid.org/packages/com.termux/
- Note: F-Droid version receives more frequent updates

### 2. Update Termux and Install Dependencies
```bash
pkg update && pkg upgrade -y
pkg install python termux-api termux-tts
```

### 3. Install ShellMate
```bash
# Clone or copy the shellmate directory to your device
# Then navigate to it:
cd shellmate

# Install Python dependencies
pip install -r requirements.txt
```

### 4. Configure API Keys
Run ShellMate and configure your API keys:
```bash
python shellmate.py
```

Go to Settings (option 6) and add your API keys:
- Groq: Free tier at https://console.groq.com
- Gemini: Free tier at https://aistudio.google.com
- DeepSeek: Free credits at https://platform.deepseek.com

### 5. Voice Features (Optional)
To enable voice input/output:
1. Install Termux:API from F-Droid: https://f-droid.org/packages/com.termux.api/
2. Grant microphone permissions in Android settings
3. Voice features will be available in the app

## Quick Start

```bash
# Start ShellMate
python shellmate.py
```

### Main Menu Options
1. **Ask AI / Chat** - Interact with AI assistant
2. **Voice Input** - Use voice commands
3. **Interactive Shell** - Natural language shell interface
4. **File Manager** - Smart file operations
5. **System Diagnostics** - View system info
6. **Settings** - Configure API keys and preferences
7. **Generate Code** - Create code in any language
8. **Debug Error** - Analyze and fix errors
9. **Code Review** - Check for issues
10. **Git Assistant** - Git operations help
11. **API Tester** - Test REST APIs
12. **Package Manager** - Manage packages

### Natural Language Examples
From anywhere in the app, you can use natural language:
- "show disk usage"
- "find all Python files modified today"
- "what's using memory"
- "ping google.com 5 times"
- "compress this folder"
- "generate a Python script for file backup"

## Configuration

Configuration is stored in `~/.shellmate/config.json`:

```json
{
  "active_provider": "groq",
  "providers": {
    "groq": {"api_key": "...", "model": "llama3-70b-8192"},
    "gemini": {"api_key": "...", "model": "gemini-1.5-flash"},
    "deepseek": {"api_key": "...", "model": "deepseek-chat"}
  },
  "voice": {
    "input_enabled": true,
    "output_enabled": true,
    "speed": 1.0
  },
  "theme": "neon_dark"
}
```

### Available Themes
- `neon_dark` - Cyan, magenta, yellow on dark background (default)
- `ocean_blue` - Blue and cyan tones
- `matrix_green` - Green on black style
- `sunset_orange` - Orange and warm tones

## Supported AI Models

### Groq Models
- llama3-70b-8192
- mixtral-8x7b-32768
- gemma2-9b-it
- llama3-8b-8192
- llama-3.1-70b-versatile
- llama-3.1-8b-instant
- (and more...)

### Gemini Models
- gemini-1.5-flash
- gemini-1.5-pro
- gemini-2.0-flash-exp
- gemini-exp-1206
- (and more...)

### DeepSeek Models
- deepseek-chat
- deepseek-coder
- deepseek-reasoner
- deepseek-v3
- deepseek-r1
- (and more...)

## Project Structure

```
shellmate/
├── shellmate.py          # Main entry point
├── requirements.txt      # Python dependencies
├── README.md            # This file
└── modules/
    ├── __init__.py      # Module init
    ├── banner.py       # Animated banner
    ├── menu.py          # Main menu
    ├── ai_core.py       # AI API integration
    ├── voice.py         # Voice I/O
    ├── settings.py      # Settings management
    ├── shell.py         # Interactive shell
    ├── code_gen.py      # Code generation
    ├── debugger.py      # Error analysis
    ├── review.py        # Code review
    ├── file_manager.py  # File operations
    ├── git_assistant.py # Git operations
    ├── termux_mgmt.py   # Termux management
    ├── history.py       # Command history
    └── display.py       # UI components
```

## Troubleshooting

### "termux-api not found"
Install Termux:API app and package:
```bash
pkg install termux-api
```

### Voice not working
1. Install Termux:API from F-Droid
2. Grant microphone permissions
3. Check with: `termux-microphone-record -f test.wav -l 1`

### "No module named 'rich'"
Install dependencies:
```bash
pip install -r requirements.txt
```

### API errors
1. Check your API key is correct
2. Check your internet connection
3. Try a different provider in Settings

## License

MIT License - Feel free to use, modify, and distribute.

## Contributing

Contributions are welcome! Please submit issues and pull requests.

## Credits

Built with:
- [Rich](https://github.com/Textualize/rich) - Beautiful terminal UI
- [pyfiglet](https://github.com/pwaller/pyfiglet) - ASCII art
- Various AI APIs (Groq, Gemini, DeepSeek)

---

**E.T.O.S ShellMate** - Your AI-Powered Terminal Companion
