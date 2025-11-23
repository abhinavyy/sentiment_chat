from conversation import Conversation
from sentiment_analyzer import SentimentAnalyzer
import re
from typing import Dict
import random

class Chatbot:
    def __init__(self):
        self.conversation = Conversation()
        self.sentiment_analyzer = SentimentAnalyzer()
        self.name = "SentimentBot"
        self.context = {}
        self.show_individual_sentiments = True
    
    def analyze_user_message(self, user_input: str) -> Dict:
        sentiment = self.sentiment_analyzer.analyze_sentiment(user_input)
        return sentiment
    
    def get_bot_response(self, user_input: str) -> str:
        user_input_lower = user_input.lower().strip()
        
        greetings = ['hello', 'hi', 'hey', 'hola', 'greetings', 'sup', 'morning', 'evening']
        farewells = ['bye', 'exit', 'quit', 'goodbye', 'cya', 'later', 'stop', 'end']
        gratitude = ['thanks', 'thank you', 'appreciate', 'helpful']
        negatives = ['sad', 'bad', 'angry', 'upset', 'depressed', 'hate', 'terrible', 'awful', 'pain']
        positives = ['happy', 'good', 'great', 'awesome', 'excited', 'love', 'wonderful', 'best']
        
        
        if any(word in user_input_lower for word in farewells):
            return random.choice([
                "Goodbye! I'll save our conversation history for you.",
                "Take care! Remember, I'm here whenever you need to talk.",
                "Bye for now. I hope this chat was helpful to you.",
                "Closing the session. Have a peaceful rest of your day."
            ])

        if any(word in user_input_lower for word in greetings):
            return random.choice([
                "Hello! I'm here to listen. How are you feeling right now?",
                "Hi there. What's on your mind today?",
                "Hey! I'm ready to help you process your emotions. Where should we start?",
                "Greetings. I am here to support you. How has your day been?"
            ])

        if any(word in user_input_lower for word in gratitude):
            return "You're very welcome. I'm glad I could help."
        
        if any(word in user_input_lower for word in negatives):
            return random.choice([
                "I hear that you're going through a tough time. Do you want to vent about it?",
                "It sounds like things are difficult right now. What triggered these feelings?",
                "I'm sorry you're feeling that way. Identifying the cause is the first step. Can you tell me more?",
                "That sounds heavy. I'm listening—take your time explaining it."
            ])

        if any(word in user_input_lower for word in positives):
            return random.choice([
                "That's wonderful to hear! What made you feel this way?",
                "I'm glad things are going well! It's important to celebrate these moments.",
                "That sounds really positive. How does that affect your overall mood?",
                "It's great to see you expressing joy. Tell me more about it!"
            ])
                
        if len(user_input.split()) < 3:
            return "Could you elaborate a bit more on that?"

        return random.choice([
            "I appreciate you sharing that. Could you tell me more about how this is making you feel emotionally?",
            "I see. How long have you been feeling this way?",
            "Thank you for sharing. When you say that, what thoughts come to your mind?",
            "I'm listening. How does that situation impact your day-to-day life?",
            "That's an interesting point. deeply. What do you think is the root cause of that?",
            "Go on, I'm here to listen."
        ])
    def analyze_conversation(self) -> dict:
        return self.conversation.analyze_conversation()