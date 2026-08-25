# Gemini Chatbot Pro Personal Project

I built an intelligent AI chatbot with memory, personality, and a beautiful GUI interface. Built with Google's Gemini API and PyQt6.

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)

## Features

- **Modern GUI Interface** - Clean, intuitive design with color-coded messages
- **Persistent Memory** - Remembers user details, interests, and conversation history
- **Natural Conversations** - Engaging personality with warm, human-like responses
- **Fast Responses** - Optimized for speed with automatic model fallback
- **Memory Dashboard** - Visual display of what the bot remembers
- **Smart Context** - Maintains conversation context intelligently
- **Auto-Save** - Automatically saves conversations and memories
- **Multiple Models** - Falls back to different models if one fails

## Quick Start

### Prerequisites

- Python 3.8 or higher
- Google Gemini API key ([Get it free](https://aistudio.google.com/apikey))

### Installation

1. **Clone or download this repository**

2. **Navigate to the project folder:**

cd gemini-chatbot-pro


### Intall dependencies:
pip install -r requirements.txt

## Requirements package
- google-generativeai - Gemini API client

- PyQt6 - GUI framework

- python-dotenv - Environment variables

- colorama - Terminal colors

- numpy - Numerical operations

## create a .env file:
echo GEMINI_API_KEY=your_api_key_here > .env


## Createing project Structure:

# Create subdirectories
mkdir chatbot interfaces data data\memory data\conversations templates static

# Create Python package files
echo. > chatbot\__init__.py
echo. > interfaces\__init__.py

### Runnibg the ChatbotL

#GUI Mode (Recommended)
python main.py --mode gui

# Terminal Mode
python main.py --mode terminal

# With specific API key
python main.py --mode gui --api-key YOUR_API_KEY

# With specific model
python main.py --mode gui --model gemini-3.6-flash

### Memory System:
# The chatbot automatically stores:

- Your Name: Detects when you introduce yourself

- Interests: Extracts from phrases like "I like..." or "I love..."

- Topics: Tracks discussion subjects

- Preferences: Notes likes and dislikes

- Conversation History: Stores recent discussions

- Emotional Patterns: Detects mood trends

### Memory Storage: 
- data/memory/memory_data.json - Main memory file

- data/memory/metadata.json - User metadata


### To clear all memories:

- GUI: Click "Clear Memory" button

- Terminal: Type /forget

- Manual: Delete files in data/memory/

### Configuration (Available Models):
The chatbot automatically tries these models in order:

- gemini-3.5-flash-lite (Fastest, recommended)

- gemini-flash-lite-latest

- gemini-3.6-flash

- gemini-3.5-flash

- gemini-flash-latest

- gemini-2.5-flash

- gemini-2.5-pro (Most powerful)


### Troubleshooting
## Common Issues and Solutions
~ "No API key found"

Create .env file with GEMINI_API_KEY=your_key

Or use --api-key flag when running

Check for spaces or quotes in key

~ "Quota exceeded"

Free tier allows ~20 requests/day

Wait 24 hours for reset

The bot will try fallback models automatically

Create new API key for more quota

~ "Module not found"

bash
pip install -r requirements.txt

### Lisence
MIT License

Copyright (c) 2024 Gemini Chatbot Pro

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

### Acknowlegements: 
1. Google Gemini API - AI model

2. PyQt6 - GUI framework

3. colorama - Terminal colors

4. python-dotenv - Environment variables

5. Google AI Studio - API key management

### Roadmap:
 
## Coming Soon:
1. Web interface with Flask
2. Voice input/output
3. Image generation
4. Multi-language support
5. User profiles
6. Conversation export

## Future Plans
1. Plugin system
2. Mobile app
3. Cloud sync
4. Advanced analytics
5. Custom training
6. API integration

## Under Consideration:
1. Blockchain integration
2. AR/VR interface
3. Neural network customization
4. Real-time translation
5. Sentiment analysis
6. Automated tasks


### Learning Resorces:
1. Python Basics:
- Python.org Tutorials
- Real Python
- W3Schools

2. PyQt6:
- PyQt6 Documentation
- PyQt6 Tutorial

3. Gemini API:
- Google AI Documentation
- Gemini API Reference

4. Git/GitHub:
- Git Handbook
- GitHub Skills
