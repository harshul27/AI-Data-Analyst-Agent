# memory_manager.py - Session Memory Management with 1-hour refresh
import time
import datetime
from typing import Dict, Any, Optional, List
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage

class SessionMemory:
    """Manages session memory with automatic cleanup after 1 hour"""
    
    def __init__(self, max_age_seconds: int = 3600):  # 1 hour default
        self.max_age_seconds = max_age_seconds
        self.created_at = time.time()
        self.chat_history: List[BaseMessage] = []
        self.data_path: Optional[str] = None
        self.last_activity = time.time()
    
    def is_expired(self) -> bool:
        """Check if session has expired (older than max_age_seconds)"""
        age = time.time() - self.created_at
        return age > self.max_age_seconds
    
    def update_activity(self):
        """Update last activity timestamp"""
        self.last_activity = time.time()
    
    def add_message(self, message: BaseMessage):
        """Add a message to chat history"""
        self.chat_history.append(message)
        self.update_activity()
    
    def get_chat_history(self, max_messages: int = 20) -> List[BaseMessage]:
        """Get recent chat history (last N messages to prevent context overflow)"""
        self.update_activity()
        return self.chat_history[-max_messages:]
    
    def clear_history(self):
        """Clear chat history"""
        self.chat_history = []
        self.update_activity()
    
    def get_age_seconds(self) -> float:
        """Get age of session in seconds"""
        return time.time() - self.created_at
    
    def get_age_formatted(self) -> str:
        """Get formatted age string"""
        age = self.get_age_seconds()
        if age < 60:
            return f"{int(age)} seconds"
        elif age < 3600:
            return f"{int(age/60)} minutes"
        else:
            hours = int(age / 3600)
            minutes = int((age % 3600) / 60)
            return f"{hours}h {minutes}m"
    
    def reset(self):
        """Reset the session (clear history, reset timestamps)"""
        self.created_at = time.time()
        self.last_activity = time.time()
        self.chat_history = []
        self.data_path = None

class MemoryManager:
    """Global memory manager for multiple sessions"""
    
    def __init__(self):
        self.sessions: Dict[str, SessionMemory] = {}
    
    def get_session(self, session_id: str) -> SessionMemory:
        """Get or create a session"""
        if session_id not in self.sessions:
            self.sessions[session_id] = SessionMemory()
        elif self.sessions[session_id].is_expired():
            # Session expired, reset it
            self.sessions[session_id].reset()
        return self.sessions[session_id]
    
    def cleanup_expired(self):
        """Remove expired sessions"""
        expired_ids = [
            sid for sid, session in self.sessions.items()
            if session.is_expired()
        ]
        for sid in expired_ids:
            del self.sessions[sid]
    
    def get_all_sessions_info(self) -> Dict[str, Dict[str, Any]]:
        """Get info about all sessions"""
        self.cleanup_expired()
        return {
            sid: {
                "age": session.get_age_formatted(),
                "message_count": len(session.chat_history),
                "is_expired": session.is_expired()
            }
            for sid, session in self.sessions.items()
        }

# Global memory manager instance
memory_manager = MemoryManager()
