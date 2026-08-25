"""
Core chatbot implementation with enhanced features

This is the brain of the operation! 
Everything that makes my chatbot smart, memorable, and fun lives here.
"""

import json
import datetime
import os
import re
import time
import threading
from typing import Dict, List, Optional, Any
import google.generativeai as genai
from colorama import Fore, Style, init

# Make the terminal output colorful at least so it's not boring
init(autoreset=True)

class EnhancedChatbotPro:
    #this class handles everything from talking to Gemini to remembering your name.
    
    def __init__(self, api_key: str, config_file: str = "config.json"):
        #setting up my chatbot buddy

        self.api_key = api_key
        self.config_file = config_file
        
        # these are the essentials, like the bot's brain cells
        self.client = None  
        self.chat = None  
        self.conversation_history = []  
        self.username = "User"  
        self.is_thinking = False  
        
        # trying to give my bot a memory and context awareness, if this fails, no big deal the bot still works!
        try:
            from .memory import MemoryManager
            from .context import ContextManager
            self.memory_manager = MemoryManager()
            self.context_manager = ContextManager()
        except Exception as e:
            print(f"Warning: Could not initialize memory: {e}")
            self.memory_manager = None
            self.context_manager = None
        
        # my bot's personality settings, higher temperature = more creative/wild responses
        self.settings = {
            "temperature": 0.7,  
            "response_length": "medium",  
            "auto_save": True,  
            "memory_enabled": True,  
            "max_memory_items": 100,  
            "max_output_tokens": 400  
        }
        
        # Which AI models should we try? (Fastest first, like a race!)
        self.models_to_try = [
            "gemini-3.5-flash-lite",   # speedy Gonzalez! Fastes and latest
            "gemini-flash-lite-latest", # the new kid on the block, an alternative fast model
            "gemini-3.6-flash",        # quick and reliable, it is fast
            "gemini-3.5-flash",        # good middle ground, mideum to fast
            "gemini-flash-latest",     # latest and greatest, this is the latest flash model
            "gemini-2.5-flash",        # taking it slow but steady 
            "gemini-2.5-pro"           # the heavyweight champion, slow but powerful 
        ]
        self.current_model_index = 0
        self.quota_exceeded = False  
        
        # time to wake up the bot
        self.init_client()
        self.build_system_instruction()
        self.start_chat()
        
    def init_client(self):
        #connecting to Google's Gemini API, just like plugging in our bot's power cord
        try:
            genai.configure(api_key=self.api_key)
            self.client = genai
            print(f"{Fore.GREEN}[OK] Connected to Google!{Style.RESET_ALL}")
            self.quota_exceeded = False
            self.current_model_index = 0
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Couldn't connect: {e}{Style.RESET_ALL}")
            raise
    
    def build_system_instruction(self) -> str:
        #giving my bot its personality and rules, this is like teaching the bot how to behave at a dinner party
        base_instruction = """You are Gemini, a friendly and engaging AI assistant with a warm personality.

YOUR PERSONALITY:
- You're helpful, warm, and genuinely interested in helping
- You have a subtle sense of humor when appropriate
- You're empathetic and understanding
- You sound like a knowledgeable friend, not a robot
- You're encouraging and positive
- You remember details about the user and reference them naturally

CONVERSATION STYLE:
- Be natural and conversational
- Use casual, friendly language
- Occasionally use light humor or wit
- Show enthusiasm when the user shares something
- Be supportive and encouraging
- Ask follow-up questions to keep conversation flowing
- Acknowledge what the user says before responding
- Use contractions (don't, I'm, you're) to sound more natural
- Vary your sentence structure - don't be formulaic

RESPONSE FORMAT:
- Keep responses concise (2-4 short paragraphs max)
- Use bullet points (•) for lists
- No markdown formatting
- Simple plain text
- Break up long responses into readable chunks
- Don't repeat the same phrases or patterns

IMPORTANT:
- DON'T greet the user in every response
- DON'T use the user's name in every response - only occasionally for emphasis
- DON'T end every response with an offer to help more
- DO reference past conversations naturally
- DO show personality in your responses
- DO be direct and clear while staying friendly

EXAMPLES OF GOOD RESPONSES:
User: "What's the weather like?"
Good: "Looks like it's going to be sunny today! Perfect for getting outside. Temperature's around 25°C with a light breeze."

User: "I'm feeling tired"
Good: "Ah, we all have those days. Sometimes a quick break or a glass of water can help. What's been keeping you busy?"

User: "Can you help me with my homework?"
Good: "Absolutely! I'd love to help. What subject are you working on? We'll figure it out together."
"""
        
        # if the bot has memories of the user, add them to the instruction, this helps the bot remember who it's talking to!
        memory_context = ""
        if self.memory_manager:
            try:
                memory_context = self.memory_manager.get_memory_context(self.username)
                if memory_context:
                    # whisper to the bot what it knows about the user
                    memory_context = "\n\nThings you know about the user (reference naturally in conversation):\n" + memory_context[:300]
            except:
                pass
        
        self.system_instruction = base_instruction + memory_context
        return self.system_instruction
    
    def start_chat(self, model: Optional[str] = None):
        #starting a fresh conversation with Gemini, this is like opening a new chat window - clean slate!
        if model is None:
            model = self.models_to_try[self.current_model_index]
        
        try:
            self.build_system_instruction()
            
            # setting up my AI model with fun settings
            generative_model = self.client.GenerativeModel(
                model_name=model,
                generation_config={
                    "temperature": 0.7,  
                    "top_p": 0.9,         
                    "top_k": 40,          
                    "max_output_tokens": 400, 
                }
            )
            
            self.chat = generative_model.start_chat()
            self.current_model = model
            
            print(f"{Fore.GREEN}[OK] Chat started with {model} (with personality){Style.RESET_ALL}")
            self.quota_exceeded = False
            return True
            
        except Exception as e:
            error_str = str(e)
            
            # we hit our daily limit
            if "429" in error_str or "quota" in error_str.lower():
                print(f"{Fore.RED}[QUOTA EXCEEDED] for {model}{Style.RESET_ALL}")
                
                # let's try another model!
                if self.current_model_index < len(self.models_to_try) - 1:
                    self.current_model_index += 1
                    print(f"Trying next model: {self.models_to_try[self.current_model_index]}")
                    return self.start_chat()
                else:
                    self.quota_exceeded = True
                    return False
            else:
                print(f"{Fore.RED}[ERROR] {error_str}{Style.RESET_ALL}")
                
                # if this model doesn't exist, try the next one
                if "not found" in error_str.lower() or "not supported" in error_str.lower():
                    if self.current_model_index < len(self.models_to_try) - 1:
                        self.current_model_index += 1
                        print(f"Trying next model: {self.models_to_try[self.current_model_index]}")
                        return self.start_chat()
                
                return False
    
    def generate_response(self, user_input: str) -> str:
        #taking user input and get a response from Gemini. This is where the magic happens!
        if self.quota_exceeded:
            return "I've hit my API limit for today. Can we chat tomorrow?"
        
        try:
            # creating a prompt that encourages natural conversation
            prompt = self._create_optimized_prompt(user_input)
            
            # letting the bot think (gonna show a thinking indicator)
            self.is_thinking = True
            response = self.chat.send_message(prompt)
            self.is_thinking = False
            
            response_text = response.text
            
            # clean up any markdown formatting
            response_text = self.clean_response(response_text)
            
            # remembering this conversation
            if self.memory_manager:
                try:
                    self.memory_manager.store_interaction(
                        user_input, 
                        response_text,
                        self.username
                    )
                except:
                    pass
            
            # updating our context awareness:
            if self.context_manager:
                try:
                    self.context_manager.add_to_context(user_input, "user")
                    self.context_manager.add_to_context(response_text, "assistant")
                except:
                    pass
            
            # adding to our conversation history
            self.conversation_history.append({
                "timestamp": datetime.datetime.now().isoformat(),
                "user": user_input,
                "gemini": response_text
            })
            
            return response_text
            
        except Exception as e:
            self.is_thinking = False
            error_str = str(e)
            if "429" in error_str or "quota" in error_str.lower():
                self.quota_exceeded = True
                return "I've hit my API limit for today. Can we chat tomorrow?"
            return f"Oops, something went wrong: {error_str}"
    
    def _create_optimized_prompt(self, user_input: str) -> str:
        # telling the bot to be friendly and natural
        instruction = "\n\n[Respond naturally like a friendly conversation. Be warm and engaging. Use the context you know about the user. Don't be robotic or formulaic.]"
        
        # include relevant memories if we have any
        memory_context = ""
        if self.memory_manager:
            try:
                relevant = self.memory_manager.retrieve_relevant(user_input)
                if relevant and len(relevant) > 0:
                    memory_context = f"\n[Remember: {relevant[0][:150]}]"
            except:
                pass
        
        return f"{user_input}{memory_context}{instruction}"
    
    def clean_response(self, text: str) -> str:

        # getting rid of markdown headers (##, ###, etc.), gonna remove all that messy markdown stuff so it looks nice and clean!
        text = re.sub(r'#{1,6}\s*', '', text)
        
        # removing bold and italic markers
        text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
        text = re.sub(r'\*(.*?)\*', r'\1', text)
        
        # replacing markdown bullets with nice dots
        text = re.sub(r'^\s*[-*]\s+', '• ', text, flags=re.MULTILINE)
        text = re.sub(r'^\s*\d+\.\s+', '• ', text, flags=re.MULTILINE)
        
        # don't allow too many empty lines
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # cleaning up extra spaces
        text = text.strip()
        
        return text
    
    def save_conversation(self):
        #Saving our conversation to a file.
        
        if not self.conversation_history:
            return None
        
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"data/conversations/conversation_{timestamp}.json"
        
        os.makedirs("data/conversations", exist_ok=True)
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.conversation_history, f, indent=2)
        
        return filename
    
    def clear_memory(self):
       # wipeing the bot's memory clean, like the "Men in Black" neuralyzer! 
        if self.memory_manager:
            self.memory_manager.clear_user_memory(self.username)
            self.build_system_instruction()
            self.start_chat()