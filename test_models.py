import google.generativeai as genai 
import os 
from dotenv import load_dotenv 
load_dotenv() 
genai.configure(api_key=os.getenv('GEMINI_API_KEY')) 
 
models_to_test = ["gemini-2.0-flash", "gemini-2.0-flash-lite", "gemini-1.5-flash-8b", "gemini-1.5-pro", "gemini-1.0-pro"] 
 
for model in models_to_test: 
    try: 
        m = genai.GenerativeModel(model) 
        response = m.generate_content("Say OK") 
        print(f"✓ {model}: {response.text}") 
    except Exception as e: 
        print(f"✗ {model}: {str(e)[:100]}") 
