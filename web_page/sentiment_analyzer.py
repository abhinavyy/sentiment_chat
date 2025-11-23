from transformers import pipeline
import requests

class SentimentAnalyzer:
    def __init__(self):
        try:
            self.classifier = pipeline(
                "sentiment-analysis",
                model="cardiffnlp/twitter-roberta-base-sentiment-latest"
            )
            self.method = "huggingface"
            print("✅ Using Hugging Face transformer model for sentiment analysis")
        except Exception as e:
            print(f"⚠️  Hugging Face failed: {e}. Using TextBlob fallback.")
            from textblob import TextBlob
            self.textblob = TextBlob
            self.method = "textblob"
    
    def analyze_sentiment(self, text: str) -> dict:
        if self.method == "huggingface":
            return self._analyze_huggingface(text)
        else:
            return self._analyze_textblob(text)
    
    def _analyze_huggingface(self, text: str) -> dict:
        result = self.classifier(text)[0]
        
        label = result['label']
        score = result['score']
        
        label_map = {
            'positive': ('Positive', '😊'),
            'negative': ('Negative', '😞'), 
            'neutral': ('Neutral', '😐'),
            'LABEL_2': ('Positive', '😊'),
            'LABEL_1': ('Neutral', '😐'),
            'LABEL_0': ('Negative', '😞')
        }
        
        direction, emoji = label_map.get(label, ('Neutral', '😐'))
        
        if direction == 'Positive':
            compound_score = score
        elif direction == 'Negative':
            compound_score = -score
        else:
            compound_score = 0.0
        
        return {
            'direction': direction,
            'emoji': emoji,
            'compound_score': compound_score,
            'confidence': score,
            'scores': {
                'pos': score if direction == 'Positive' else 0.0,
                'neg': score if direction == 'Negative' else 0.0,
                'neu': score if direction == 'Neutral' else 0.0
            }
        }
    
    def _analyze_textblob(self, text: str) -> dict:
        from textblob import TextBlob
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity
        
        if polarity > 0.1:
            direction = "Positive"
            emoji = "😊"
        elif polarity < -0.1:
            direction = "Negative"
            emoji = "😞"
        else:
            direction = "Neutral"
            emoji = "😐"
        
        return {
            'direction': direction,
            'emoji': emoji,
            'compound_score': polarity,
            'scores': {
                'pos': max(0, polarity),
                'neg': max(0, -polarity),
                'neu': 1 - abs(polarity)
            }
        }