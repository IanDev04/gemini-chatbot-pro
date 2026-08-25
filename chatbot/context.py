"""
Context management for conversations

This keeps track of what we're talking about right now,
so the bot doesn't lose the thread of the conversation!
"""

from typing import List, Dict, Any
from datetime import datetime, timedelta

class ContextManager:
    #setting up the bot's short term memory, remembers what we're currently discussing
    
    def __init__(self, max_context_items: int = 10):
        self.max_context_items = max_context_items
        self.context_history = []
        self.importance_threshold = 0.3
    
    def add_to_context(self, message: str, role: str, importance: float = 0.5):
        #add a new message to the conversation context
        self.context_history.append({
            "message": message,
            "role": role,
            "timestamp": datetime.now(),
            "importance": importance
        })
        
        # keeping things tidy, remove old stuff if we have too much
        self._prune_context()
    
    def get_context_string(self) -> str:
        # a quick summary of the recent conversation
        if not self.context_history:
            return ""
        
        context_parts = []
        for item in self.context_history[-5:]: 
            context_parts.append(f"{item['role'].capitalize()}: {item['message'][:100]}")
        
        return "\n".join(context_parts)
    
    def _prune_context(self):
        #cleaning up old context so we don't get overwhelmed
        if len(self.context_history) > self.max_context_items:
            # always keep the most recent messages
            recent = self.context_history[-3:]
            older = self.context_history[:-3]
            
            # from the older ones, keep the most important
            older.sort(key=lambda x: x['importance'], reverse=True)
            important = older[:self.max_context_items - 3]
            
            self.context_history = important + recent
    
    def mark_important(self, message_index: int):
        #flag a message as important so it sticks around longer
        if 0 <= message_index < len(self.context_history):
            self.context_history[message_index]['importance'] = 1.0
    
    def clear(self):
        #wiping the current context clean
        self.context_history = []
    
    def get_topic_summary(self) -> str:
        # this is where we try to figure out what we're talking about
        if not self.context_history:
            return "No active conversation"
        
        # grabing some words from recent messages:
        recent_topics = []
        for item in self.context_history[-5:]:
            words = item['message'].split()[:10]
            recent_topics.extend(words)
        
        # getting the unique topics
        unique_topics = list(set(recent_topics))[:5]
        return f"Discussing: {', '.join(unique_topics)}"