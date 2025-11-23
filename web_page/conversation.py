import json
import datetime
from typing import List, Dict

class Conversation:
    def __init__(self):
        self.messages: List[Dict] = []
        self.start_time = datetime.datetime.now()
        self.message_sentiments: List[Dict] = []
    
    def add_message(self, user_input: str, bot_response: str, sentiment: Dict = None):
        message = {
            'user': user_input,
            'bot': bot_response,
            'timestamp': datetime.datetime.now().isoformat(),
            'sentiment': sentiment
        }
        self.messages.append(message)
        
        if sentiment:
            self.message_sentiments.append({
                'message': user_input,
                'timestamp': datetime.datetime.now().isoformat(),
                'sentiment': sentiment
            })
    
    def get_full_conversation_text(self) -> str:
        user_messages = [msg['user'] for msg in self.messages]
        return ' '.join(user_messages)
    
    def get_conversation_duration(self) -> str:
        end_time = datetime.datetime.now()
        duration = end_time - self.start_time
        return str(duration)
    
    def get_sentiment_trend(self) -> Dict:
        if len(self.message_sentiments) < 2:
            return {"trend": "insufficient_data", "shifts": 0}
        
        sentiments = [msg['sentiment']['compound_score'] for msg in self.message_sentiments]
        
        positive_count = sum(1 for s in sentiments if s > 0.1)
        negative_count = sum(1 for s in sentiments if s < -0.1)
        neutral_count = len(sentiments) - positive_count - negative_count
        
        shifts = 0
        for i in range(1, len(sentiments)):
            prev = sentiments[i-1]
            curr = sentiments[i]
            if (prev > 0.1 and curr < -0.1) or (prev < -0.1 and curr > 0.1):
                shifts += 1
        
        if positive_count > negative_count and positive_count > neutral_count:
            trend = "improving"
        elif negative_count > positive_count and negative_count > neutral_count:
            trend = "deteriorating"
        else:
            trend = "stable"
        
        return {
            "trend": trend,
            "shifts": shifts,
            "positive_messages": positive_count,
            "negative_messages": negative_count,
            "neutral_messages": neutral_count,
            "sentiment_scores": sentiments
        }
    
    def analyze_conversation(self) -> dict:
        if not self.messages:
            return {
                'overall_mood': 'No conversation',
                'overall_mood_emoji': '😐',
                'average_sentiment': 0,
                'total_messages': 0,
                'duration': 'N/A',
                'variability': 'Low',
                'key_insights': ['Start a conversation to see analysis']
            }
        
        sentiments = [msg.get('sentiment', {}) for msg in self.messages if msg.get('sentiment')]
        
        if not sentiments:
            return {
                'overall_mood': 'Neutral',
                'overall_mood_emoji': '😐',
                'average_sentiment': 0,
                'total_messages': len(self.messages),
                'duration': 'N/A',
                'variability': 'Low',
                'key_insights': ['No sentiment data available']
            }
        
        sentiment_scores = [s.get('compound_score', 0) for s in sentiments]
        average_sentiment = sum(sentiment_scores) / len(sentiment_scores)
        
        if average_sentiment > 0.1:
            overall_mood = "Positive"
            overall_emoji = "😊"
        elif average_sentiment < -0.1:
            overall_mood = "Negative"
            overall_emoji = "😞"
        else:
            overall_mood = "Neutral"
            overall_emoji = "😐"
        
        pos_count = sum(1 for s in sentiments if s.get('direction') == 'Positive')
        neg_count = sum(1 for s in sentiments if s.get('direction') == 'Negative')
        neu_count = sum(1 for s in sentiments if s.get('direction') == 'Neutral')
        
        import math
        if len(sentiment_scores) > 1:
            variance = sum((x - average_sentiment) ** 2 for x in sentiment_scores) / len(sentiment_scores)
            std_dev = math.sqrt(variance)
            if std_dev > 0.3:
                variability = "High"
            elif std_dev > 0.15:
                variability = "Medium"
            else:
                variability = "Low"
        else:
            variability = "Low"
        
        duration = f"{len(self.messages)} messages"
        
        key_insights = []
        
        if pos_count > neg_count and pos_count > neu_count:
            key_insights.append("Overall positive conversation tone")
        elif neg_count > pos_count and neg_count > neu_count:
            key_insights.append("Conversation leaned toward negative emotions")
        else:
            key_insights.append("Mostly neutral emotional tone")
        
        if variability == "High":
            key_insights.append("Significant emotional changes during conversation")
        elif variability == "Medium":
            key_insights.append("Moderate emotional variation")
        else:
            key_insights.append("Consistent emotional state throughout")
        
        if abs(average_sentiment) > 0.5:
            key_insights.append("Strong emotional intensity in messages")
        elif abs(average_sentiment) > 0.2:
            key_insights.append("Moderate emotional expression")
        else:
            key_insights.append("Subtle emotional undertones")
        
        trend = self.get_sentiment_trend()
        if trend['trend'] == 'improving':
            key_insights.append("Mood improved as conversation progressed")
        elif trend['trend'] == 'deteriorating':
            key_insights.append("Mood declined during the conversation")
        
        return {
            'overall_mood': overall_mood,
            'overall_mood_emoji': overall_emoji,
            'average_sentiment': average_sentiment,
            'total_messages': len(self.messages),
            'duration': duration,
            'variability': variability,
            'sentiment_distribution': {
                'positive': pos_count,
                'negative': neg_count,
                'neutral': neu_count
            },
            'key_insights': key_insights
        }
    
    def save_conversation(self, filename: str = None):
        if not filename:
            filename = f"conversation_{self.start_time.strftime('%Y%m%d_%H%M%S')}.json"
        
        conversation_data = {
            'start_time': self.start_time.isoformat(),
            'end_time': datetime.datetime.now().isoformat(),
            'duration': self.get_conversation_duration(),
            'messages': self.messages,
            'sentiment_trend': self.get_sentiment_trend()
        }
        
        import os
        os.makedirs("data/conversations", exist_ok=True)
        with open(f"data/conversations/{filename}", 'w') as f:
            json.dump(conversation_data, f, indent=2)