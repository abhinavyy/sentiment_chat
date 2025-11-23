import os
import sys

# Add src to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.chatbot import Chatbot

def main():
    # Create data directories if they don't exist
    os.makedirs('data/conversations', exist_ok=True)
    
    # Initialize and start chatbot
    chatbot = Chatbot()
    chatbot.start_chat()

if __name__ == "__main__":
    main()