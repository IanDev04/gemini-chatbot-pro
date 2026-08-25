#!/usr/bin/env python3
"""
Gemini Chatbot Pro - Main Entry Point

This is where everything starts! This file handles:
- Reading command line arguments (like --mode gui)
- Loading your API key from the .env file
- Starting the right interface (terminal, GUI, or web)
- Handling any errors gracefully

Run with: python main.py --mode [terminal|gui|web]
"""

import argparse
import os
from dotenv import load_dotenv

#loading environment variables from .env file, this is where we keep the API key safe and sound
load_dotenv()

def main():
    """
    The main function that kicks everything off.
    Think of this as the front door to your chatbot!
    """
    
    # setting up the command line argument parser
    #so this lets users type things like --mode gui or --api-key ABC123
    parser = argparse.ArgumentParser(
        description='Gemini Chatbot Pro - Your AI Assistant with Memory',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --mode terminal
  python main.py --mode gui
  python main.py --mode web --port 5000
  python main.py --mode terminal --api-key YOUR_KEY
        """
    )
    
    
    # This decides whether you get the terminal, GUI, or web version
    parser.add_argument(
        '--mode', 
        choices=['terminal', 'gui', 'web'],
        default='terminal',
        help='How do you want to chat? (terminal, gui, or web)'
    )
    
    
    # passing the API key here OR put it in the .env file
    parser.add_argument(
        '--api-key',
        help='Your Gemini API key (or just put it in the .env file)'
    )
    
    
    # this is only used if you are running the web version
    parser.add_argument(
        '--port',
        type=int,
        default=5000,
        help='Which port should the web interface use? (default: 5000)'
    )
    
    # adding the --model argument
    # this lets the user pick a specific Gemini model if they want
    parser.add_argument(
        '--model',
        help='Want to use a specific Gemini model? Lemme know here'
    )
    
    # actually read what the user typed
    args = parser.parse_args()
    
    # figuring out where to get the API key from
    #so first check if the user passed it as an argument, then check the .env file
    api_key = args.api_key or os.getenv('GEMINI_API_KEY')
    
    # if i still don't have a key, we can't go any further
    if not api_key:
        print("Oops! I can't find your API key!")
        print("Here's how to fix it:")
        print("1. Create a .env file with: GEMINI_API_KEY=your_api_key_here")
        print("   OR")
        print("2. Run with: python main.py --api-key YOUR_API_KEY")
        exit(1)
    
    try:
        #letting the user know we are getting things ready
        print(f"Getting your {args.mode} chatbot ready...")
        
        # creating the chatbot instance:
        #this is where the magic happens, it sets up memory, context, etc.
        from chatbot.core import EnhancedChatbotPro
        chatbot = EnhancedChatbotPro(api_key)
        
        # if the user specified a model, move it to the front of the line
        if args.model:
            chatbot.models_to_try.insert(0, args.model)
        
        # launching whatever interface the user asks for
        if args.mode == 'terminal':
            #classic terminal version
            from interfaces.terminal import TerminalInterface
            interface = TerminalInterface(chatbot)
            interface.run()
            
        elif args.mode == 'gui':
            # so this is the fancy GUI version with buttons and colors (currently using it now rather than the termial)
            from interfaces.gui import GUIInterface
            interface = GUIInterface(chatbot)
            interface.run()
            
        elif args.mode == 'web':
            #this is the web version that runs in your browser (to be added)
            from interfaces.web import WebInterface
            interface = WebInterface(chatbot)
            interface.run(port=args.port)
            
    except KeyboardInterrupt:
        #user pressed Ctrl+C, means they want to leave
        print("\n\nGoodbye! Thanks for chatting!")
        
    except Exception as e:
        #something went wrong...show the error
        print(f"Oh no! Something went wrong: {e}")
        import traceback
        traceback.print_exc()
        exit(1)

#this is the standard Python way of saying "start here"
if __name__ == "__main__":
    main()