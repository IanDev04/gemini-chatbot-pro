"""
Terminal interface for chatbot

For those who prefer the classic command-line experience! 
"""

from colorama import Fore, Style, init
import sys
import time
import threading

init(autoreset=True)

class TerminalInterface:
    # the old school way to chat, right in your terminal
    
    def __init__(self, chatbot):
        self.chatbot = chatbot
        self.running = True
    
    def run(self):
        # starting the terminal chat loop
        self._show_welcome()
        
        while self.running:
            try:
                user_input = input(f"\n{Fore.YELLOW}You: {Style.RESET_ALL}").strip()
                
                if not user_input:
                    continue
                
                # checking if the user wants to leave
                if user_input.lower() in ['/exit', 'exit', 'quit']:
                    self.running = False
                    print(f"\n{Fore.CYAN}Goodbye! Thanks for chatting!{Style.RESET_ALL}")
                    break
                
                # handling special commands
                if user_input.startswith('/'):
                    self._handle_command(user_input)
                    continue
                
                #letting the user know that the bot is thinking
                print(f"{Fore.CYAN}Thinking...{Style.RESET_ALL}", end='\r')
                
                # the bot's response
                response = self.chatbot.generate_response(user_input)
                
                #clear the thinking message
                print(" " * 20, end='\r')
                
                #show the response nicely
                print(f"\n{Fore.MAGENTA}Gemini: {Style.RESET_ALL}")
                print(f"{Fore.WHITE}{'-' * 50}{Style.RESET_ALL}")
                print(f"{Fore.GREEN}{response}{Style.RESET_ALL}")
                print(f"{Fore.WHITE}{'-' * 50}{Style.RESET_ALL}")
                
            except KeyboardInterrupt:
                print(f"\n{Fore.CYAN}Goodbye!{Style.RESET_ALL}")
                self.running = False
                break
            except Exception as e:
                print(f"\n{Fore.RED}[ERROR] {e}{Style.RESET_ALL}")
    
    def _show_welcome(self):
       #showing a nice welcome banner
        print(f"""
{Fore.CYAN}{'=' * 60}{Style.RESET_ALL}
{Fore.CYAN}GEMINI CHATBOT PRO - ENHANCED{Style.RESET_ALL}
{Fore.CYAN}{'=' * 60}{Style.RESET_ALL}
{Fore.GREEN}Welcome!{Style.RESET_ALL}
{Fore.GREEN}Type /help for commands{Style.RESET_ALL}
{Fore.GREEN}Type /exit to quit{Style.RESET_ALL}
{Fore.CYAN}{'=' * 60}{Style.RESET_ALL}
""")
    
    def _handle_command(self, command: str):
        #to figure out what slash command was typed
        cmd = command.lower()
        
        if cmd == '/help':
            self._show_help()
        elif cmd == '/clear':
            self.chatbot.conversation_history = []
            self.chatbot.start_chat()
            print(f"{Fore.GREEN}[OK] History cleared{Style.RESET_ALL}")
        elif cmd == '/memory':
            self._show_memory()
        elif cmd == '/stats':
            self._show_stats()
        elif cmd == '/save':
            filename = self.chatbot.save_conversation()
            if filename:
                print(f"{Fore.GREEN}[OK] Saved to {filename}{Style.RESET_ALL}")
            else:
                print(f"{Fore.YELLOW}No conversation to save{Style.RESET_ALL}")
        elif cmd == '/forget':
            self.chatbot.clear_memory()
            print(f"{Fore.GREEN}[OK] Memory cleared{Style.RESET_ALL}")
        else:
            print(f"{Fore.RED}[ERROR] Unknown command: {command}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Type /help for available commands{Style.RESET_ALL}")
    
    def _show_help(self):
        #showing available commands
        help_text = f"""
{Fore.CYAN}COMMANDS{Style.RESET_ALL}
{Fore.CYAN}{'=' * 40}{Style.RESET_ALL}
/help    - Show this help
/clear   - Clear chat history
/memory  - Show what I remember
/stats   - Show statistics
/save    - Save conversation
/forget  - Clear all memory
/exit    - Exit chatbot
"""
        print(help_text)
    
    def _show_memory(self):
        #wat the bot remembers about the user
        if hasattr(self.chatbot, 'memory_manager') and self.chatbot.memory_manager:
            memory_context = self.chatbot.memory_manager.get_memory_context(
                self.chatbot.username
            )
            if memory_context:
                print(f"\n{Fore.CYAN}Memory:{Style.RESET_ALL}")
                print(memory_context)
            else:
                print(f"{Fore.YELLOW}No memories stored yet.{Style.RESET_ALL}")
        else:
            print(f"{Fore.YELLOW}Memory system not available.{Style.RESET_ALL}")
    
    def _show_stats(self):
        #to show some fun stats about our conversation
        total = len(self.chatbot.conversation_history)
        print(f"\n{Fore.CYAN}Statistics:{Style.RESET_ALL}")
        print(f"Total conversations: {total}")
        
        if self.chatbot.conversation_history:
            user_words = sum(len(entry['user'].split()) for entry in self.chatbot.conversation_history)
            ai_words = sum(len(entry['gemini'].split()) for entry in self.chatbot.conversation_history)
            print(f"User words: {user_words}")
            print(f"AI words: {ai_words}")
            print(f"Average response length: {ai_words // total} words")