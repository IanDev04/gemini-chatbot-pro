"""
Advanced memory management system

This is my bot's brain!
It remembers conversations, interests, and emotions.
"""

import json
import os
import hashlib
import datetime
from typing import Dict, List, Any, Optional
from collections import Counter

class MemoryManager:
    #setting up the bot's personal diary, remembers everything important
    
    def __init__(self, persist_dir: str = "data/memory"):
        #setting up the memory storage:
        self.persist_dir = persist_dir
        os.makedirs(persist_dir, exist_ok=True)
        
        # where we save our memories
        self.memory_file = os.path.join(persist_dir, "memory_data.json")
        self.metadata_file = os.path.join(persist_dir, "metadata.json")
        
        # loading any existing memories:
        self.memory_data = self._load_json(self.memory_file, {})
        self.metadata = self._load_json(self.metadata_file, {})
    
    def _load_json(self, filepath: str, default: Any) -> Any:
        #read a JSON file safely
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception:
            pass
        return default
    
    def _save_json(self, filepath: str, data: Any):
        #saving data to a JSON file
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving to {filepath}: {e}")
    
    def store_interaction(self, user_input: str, ai_response: str, user_id: str):
        #remembering a conversation
        timestamp = datetime.datetime.now().isoformat()
        doc_id = hashlib.md5(f"{user_input}{timestamp}".encode()).hexdigest()
        
        # figuring out the mood and topic
        emotion = self._analyze_emotion(user_input)
        topic = self._extract_topic(user_input)
        
        # creating a memory slot for this user if needed
        if user_id not in self.memory_data:
            self.memory_data[user_id] = {
                "conversations": [],
                "interests": [],
                "topics": [],
                "emotions": []
            }
        
        # adding the conversation to memory:
        self.memory_data[user_id]["conversations"].append({
            "id": doc_id,
            "timestamp": timestamp,
            "user_input": user_input[:500],
            "ai_response": ai_response[:500],
            "emotion": emotion,
            "topic": topic
        })
        
        # not gonna hoard too many conversations (keep last 100)
        if len(self.memory_data[user_id]["conversations"]) > 100:
            self.memory_data[user_id]["conversations"] = \
                self.memory_data[user_id]["conversations"][-100:]
        
        #notinge down the topic and emotion:
        if topic not in self.memory_data[user_id]["topics"]:
            self.memory_data[user_id]["topics"].append(topic)
        
        if emotion not in self.memory_data[user_id]["emotions"]:
            self.memory_data[user_id]["emotions"].append(emotion)
        
        # pick up on interests:
        interests = self._extract_interests(user_input)
        for interest in interests:
            if interest not in self.memory_data[user_id]["interests"]:
                self.memory_data[user_id]["interests"].append(interest)
        
        # saving to disk
        self._save_json(self.memory_file, self.memory_data)
    
    def retrieve_relevant(self, query: str, n_results: int = 3) -> List[str]:
        """Find past conversations related to what the user is saying"""
        relevant = []
        
        # simple word matching 
        query_words = set(query.lower().split())
        
        for user_id, data in self.memory_data.items():
            for conv in data.get("conversations", []):
                conv_text = f"{conv.get('user_input', '')} {conv.get('ai_response', '')}".lower()
                conv_words = set(conv_text.split())
                
                # checking if any words match
                if query_words & conv_words:
                    relevant.append(f"User: {conv['user_input'][:100]}\nAssistant: {conv['ai_response'][:100]}")
                    
                    if len(relevant) >= n_results:
                        return relevant
        
        return relevant
    
    def get_memory_context(self, user_id: str) -> str:
        #creating a summary of what the bot know about the user
        if user_id not in self.memory_data:
            return ""
        
        user_data = self.memory_data[user_id]
        context = "\n\nUser Context from Memory:\n"
        
        # what does the user like?
        if user_data.get("interests"):
            context += f"- Interests: {', '.join(user_data['interests'][-5:])}\n"
        
        # what do we talk about?
        if user_data.get("topics"):
            context += f"- Topics discussed: {', '.join(user_data['topics'][-5:])}\n"
        
        # recent conversations:
        if user_data.get("conversations"):
            recent = user_data["conversations"][-3:]
            context += "- Recent discussions:\n"
            for conv in recent:
                context += f"  * {conv['user_input'][:50]}...\n"
        
        return context
    
    def clear_user_memory(self, user_id: str):
        #forgeting everything about a specific user
        if user_id in self.memory_data:
            del self.memory_data[user_id]
            self._save_json(self.memory_file, self.memory_data)
    
    def _analyze_emotion(self, text: str) -> str:
        #guessing the user's mood from their words
        emotion_keywords = {
            "happy": ["great", "awesome", "love", "happy", "excellent", "wonderful", "good"],
            "sad": ["sad", "unhappy", "depressed", "miserable", "terrible", "bad"],
            "angry": ["angry", "frustrated", "annoyed", "mad", "furious"],
            "anxious": ["worried", "anxious", "nervous", "stressed", "concerned"],
            "curious": ["how", "why", "what", "explain", "understand", "help"],
            "neutral": []
        }
        
        text_lower = text.lower()
        for emotion, keywords in emotion_keywords.items():
            if any(kw in text_lower for kw in keywords):
                return emotion
        return "neutral"
    
    def _extract_topic(self, text: str) -> str:
        #figuring out what the user is talking about
        topics = {
            "technology": ["computer", "software", "ai", "code", "programming", "tech", "app"],
            "science": ["science", "physics", "chemistry", "biology", "research", "space"],
            "art": ["art", "music", "painting", "creative", "design", "movie", "book"],
            "health": ["health", "diet", "exercise", "medical", "fitness", "doctor"],
            "education": ["learn", "study", "school", "course", "education", "teacher"],
            "business": ["business", "startup", "market", "finance", "investment", "money"]
        }
        
        text_lower = text.lower()
        for topic, keywords in topics.items():
            if any(kw in text_lower for kw in keywords):
                return topic
        return "general"
    
    def _extract_interests(self, text: str) -> List[str]:
        #pick up on things the user likes
        interest_patterns = ["i like", "i love", "i enjoy", "i'm interested in", "my hobby", "i prefer"]
        interests = []
        
        text_lower = text.lower()
        for pattern in interest_patterns:
            if pattern in text_lower:
                parts = text_lower.split(pattern, 1)
                if len(parts) > 1:
                    words = parts[1].strip().split()[:3]
                    if words:
                        interests.append(" ".join(words))
        
        return interests