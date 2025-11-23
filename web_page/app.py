import json
import os
import sys
from datetime import datetime
import plotly.graph_objects as go
import streamlit as st

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from chatbot import Chatbot

st.set_page_config(page_title="Emotion AI Chat", page_icon="💬", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    .main { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 2rem; }
    .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 2rem; border-radius: 16px; text-align: center; margin-bottom: 2rem; box-shadow: 0 10px 30px rgba(0,0,0,0.2); }
    .header h1 { margin: 0; font-size: 2.5rem; font-weight: 700; }
    .user-message { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 1rem 1.25rem; border-radius: 18px 18px 4px 18px; margin: 0.75rem 0; max-width: 80%; margin-left: auto; box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3); }
    .bot-message { background: #f8f9fa; color: #2d3748; padding: 1rem 1.25rem; border-radius: 18px 18px 18px 4px; margin: 0.75rem 0; max-width: 80%; box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08); border: 1px solid #e2e8f0; }
    .message-meta { font-size: 0.75rem; opacity: 0.7; margin-top: 0.5rem; }
    .sentiment-badge { display: inline-block; padding: 0.25rem 0.75rem; border-radius: 12px; font-size: 0.8rem; font-weight: 600; margin-left: 0.5rem; }
    .positive-badge { background: #c6f6d5; color: #22543d; }
    .negative-badge { background: #fed7d7; color: #742a2a; }
    .neutral-badge { background: #e2e8f0; color: #2d3748; }
    .metric-card { background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%); color: white; padding: 1rem; border-radius: 12px; text-align: center; box-shadow: 0 4px 12px rgba(79, 70, 229, 0.3); }
    .metric-value { font-size: 2rem; font-weight: 700; margin: 0.5rem 0; }
    .metric-label { font-size: 0.9rem; opacity: 0.9; }
    .stButton > button { border-radius: 10px; font-weight: 600; border: none; padding: 0.5rem 1rem; transition: all 0.3s ease; background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%); color: white; }
    .stButton > button:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(79, 70, 229, 0.4); }
    .chat-container { background: transparent; border-radius: 16px; padding: 0; max-height: 600px; overflow-y: auto; box-shadow: none; border: none; }
    .empty-state { text-align: center; padding: 3rem 1rem; color: #718096; background: transparent; margin-bottom: 1rem; }
    .empty-state-icon { font-size: 4rem; margin-bottom: 1rem; }
    .complete-banner { background: linear-gradient(135deg, #10b981 0%, #059669 100%); color: white; padding: 1rem; border-radius: 12px; text-align: center; margin: 1rem 0; box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3); }
    .analysis-empty-state { text-align: center; padding: 2rem 1rem; color: #718096; background: transparent; height: 100%; display: flex; flex-direction: column; justify-content: center; align-items: center; }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "chatbot" not in st.session_state:
    st.session_state.chatbot = Chatbot()
if "show_conversation_analysis" not in st.session_state:
    st.session_state.show_conversation_analysis = False
if "conversation_history" not in st.session_state:
    st.session_state.conversation_history = []
if "current_view" not in st.session_state:
    st.session_state.current_view = "chat"
if "conversation_complete" not in st.session_state:
    st.session_state.conversation_complete = False
if "current_conversation_id" not in st.session_state:
    st.session_state.current_conversation_id = None

DATA_FOLDER = "data"
os.makedirs(DATA_FOLDER, exist_ok=True)

def load_conversation_history():
    history = []
    if os.path.exists(DATA_FOLDER):
        for filename in os.listdir(DATA_FOLDER):
            if filename.endswith('.json'):
                try:
                    with open(os.path.join(DATA_FOLDER, filename), 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        if 'messages' in data:
                            mood = data['conversation_summary'].get('overall_mood', 'Neutral').lower()
                            history.append({
                                "conversation_id": filename.replace('.json', ''),
                                "timestamp": data.get('report_generated', ''),
                                "messages": data['messages'],
                                "analysis": {
                                    'overall_mood': data['conversation_summary'].get('overall_mood', 'Neutral'),
                                    'overall_mood_emoji': '😊' if mood == 'positive' else '😐' if mood == 'neutral' else '😞',
                                    'total_messages': data['conversation_summary'].get('total_messages', 0),
                                    'average_sentiment': data['conversation_summary'].get('average_sentiment', 0),
                                    'variability': data['conversation_summary'].get('emotional_variability', 'Medium'),
                                    'key_insights': data.get('key_insights', [])
                                }
                            })
                except Exception as e:
                    st.error(f"Error loading {filename}: {str(e)}")
    return sorted(history, key=lambda x: x['timestamp'], reverse=True)

def save_conversation_to_file(conversation_id=None):
    if not st.session_state.chatbot.conversation.messages:
        return None
    try:
        analysis = st.session_state.chatbot.analyze_conversation()
        messages = st.session_state.chatbot.conversation.messages
        report_data = {
            "report_generated": datetime.now().isoformat(),
            "conversation_summary": {
                "total_messages": len(messages),
                "duration": st.session_state.chatbot.conversation.get_conversation_duration(),
                "overall_mood": analysis.get('overall_mood', 'N/A'),
                "average_sentiment": analysis.get('average_sentiment', 0),
                "emotional_variability": analysis.get('variability', 'N/A')
            },
            "sentiment_distribution": analysis.get('sentiment_distribution', {}),
            "key_insights": analysis.get('key_insights', []),
            "messages": [{"user": msg['user'], "bot": msg['bot'], "timestamp": msg['timestamp'], "sentiment": msg.get('sentiment', {})} for msg in messages],
            "sentiment_trend": st.session_state.chatbot.conversation.get_sentiment_trend()
        }
        if conversation_id is None:
            conversation_id = f"conversation_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        with open(os.path.join(DATA_FOLDER, f"{conversation_id}.json"), 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        return conversation_id
    except Exception as e:
        st.error(f"Error saving conversation: {str(e)}")
        return None

def save_current_conversation():
    if st.session_state.chatbot.conversation.messages:
        if st.session_state.current_conversation_id is None:
            st.session_state.current_conversation_id = f"conv_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        conversation_id = save_conversation_to_file(st.session_state.current_conversation_id)
        analysis = st.session_state.chatbot.analyze_conversation()
        history_item = {
            "conversation_id": conversation_id,
            "timestamp": datetime.now().isoformat(),
            "messages": st.session_state.chatbot.conversation.messages.copy(),
            "analysis": analysis
        }
        st.session_state.conversation_history = [item for item in st.session_state.conversation_history if item.get('conversation_id') != conversation_id]
        st.session_state.conversation_history.insert(0, history_item)
        st.session_state.conversation_history = st.session_state.conversation_history[:50]
        st.session_state.conversation_complete = True
        return conversation_id is not None
    return False

def start_new_conversation():
    if st.session_state.chatbot.conversation.messages and not st.session_state.conversation_complete:
        save_current_conversation()
    st.session_state.chatbot.conversation.messages = []
    st.session_state.show_conversation_analysis = False
    st.session_state.conversation_complete = False
    st.session_state.current_conversation_id = None

def generate_report():
    if not st.session_state.chatbot.conversation.messages:
        return None
    analysis = st.session_state.chatbot.analyze_conversation()
    messages = st.session_state.chatbot.conversation.messages
    report = {
        "report_generated": datetime.now().isoformat(),
        "conversation_summary": {
            "total_messages": len(messages),
            "duration": st.session_state.chatbot.conversation.get_conversation_duration(),
            "overall_mood": analysis.get('overall_mood', 'N/A'),
            "average_sentiment": analysis.get('average_sentiment', 0),
            "emotional_variability": analysis.get('variability', 'N/A')
        },
        "sentiment_distribution": analysis.get('sentiment_distribution', {}),
        "key_insights": analysis.get('key_insights', []),
        "messages": [{"user": msg['user'], "bot": msg['bot'], "timestamp": msg['timestamp'], "sentiment": msg.get('sentiment', {})} for msg in messages],
        "sentiment_trend": st.session_state.chatbot.conversation.get_sentiment_trend()
    }
    return json.dumps(report, indent=2)

def is_end_message(message):
    return any(keyword in message.lower() for keyword in ['end', 'bye', 'goodbye', 'exit', 'quit', 'stop', 'that\'s all', 'thank you'])

if not st.session_state.conversation_history:
    st.session_state.conversation_history = load_conversation_history()

# Sidebar
with st.sidebar:
    st.markdown("### 📚 Navigation")
    if st.button("💬 Current Chat", use_container_width=True):
        st.session_state.current_view = "chat"
        st.rerun()
    if st.button("📜 History", use_container_width=True):
        st.session_state.current_view = "history"
        st.rerun()
    
    st.markdown("---")
    st.markdown("### 🎛️ Actions")
    if st.button("📊 Analyze Conversation", use_container_width=True, disabled=len(st.session_state.chatbot.conversation.messages) == 0):
        st.session_state.show_conversation_analysis = True
        st.rerun()
    
    if st.session_state.chatbot.conversation.messages:
        report_data = generate_report()
        if report_data:
            st.download_button(label="📥 Download Report", data=report_data, file_name=f"emotion_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json", mime="application/json", use_container_width=True)
    
    if st.button("💾 Save & Complete", use_container_width=True, disabled=len(st.session_state.chatbot.conversation.messages) == 0 or st.session_state.conversation_complete):
        if save_current_conversation():
            st.success("✅ Conversation saved & completed!")
        else:
            st.error("❌ Failed to save conversation")
    
    if st.button("🔄 New Conversation", use_container_width=True):
        start_new_conversation()
        st.success("✅ Started new conversation!")
        st.rerun()
    
    st.markdown("**Emotion AI Chat**\n**Tip:** Type 'end', 'bye', or 'goodbye' to automatically save the conversation.")

# Main content
if st.session_state.current_view == "history":
    st.markdown('<div class="header"><h1>📜 Conversation History</h1><p>Review your completed conversations</p></div>', unsafe_allow_html=True)
    if not st.session_state.conversation_history:
        st.markdown('<div class="empty-state"><div class="empty-state-icon">📭</div><h3>No conversation history yet</h3><p>Your completed conversations will appear here</p></div>', unsafe_allow_html=True)
    else:
        for history_item in st.session_state.conversation_history:
            formatted_date = datetime.fromisoformat(history_item['timestamp']).strftime("%B %d, %Y at %I:%M %p")
            with st.expander(f"💬 Conversation from {formatted_date}"):
                analysis = history_item['analysis']
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Overall Mood", f"{analysis['overall_mood_emoji']} {analysis['overall_mood']}")
                with col2:
                    st.metric("Messages", analysis['total_messages'])
                with col3:
                    st.metric("Avg Sentiment", f"{analysis['average_sentiment']:.2f}")
                with col4:
                    st.metric("Variability", analysis['variability'])
                st.markdown("**💡 Key Insights:**")
                for insight in analysis.get('key_insights', []):
                    st.markdown(f"• {insight}")
                st.markdown("---\n**Messages:**")
                for msg in history_item['messages']:
                    sentiment_emoji = msg.get('sentiment', {}).get('emoji', '😐')
                    st.markdown(f"**You:** {msg['user']} {sentiment_emoji}\n**AI:** {msg['bot']}\n")
else:
    st.markdown('<div class="header"><h1>💬 Emotion AI Chat</h1></div>', unsafe_allow_html=True)
    if st.session_state.conversation_complete:
        st.markdown('<div class="complete-banner"><h3>✅ Conversation Complete</h3><p>This conversation has been saved. Start a new conversation to continue chatting.</p></div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1], gap="large")
    
    with col1:
        messages = st.session_state.chatbot.conversation.messages
        if messages:
            st.markdown("### 💭 Conversation")
            st.markdown('<div class="chat-container">', unsafe_allow_html=True)
            for msg in messages:
                sentiment = msg.get("sentiment", {})
                direction = sentiment.get("direction", "Neutral")
                emoji = sentiment.get("emoji", "😐")
                badge_class = f"{direction.lower()}-badge"
                st.markdown(f'<div class="user-message"><div>{msg["user"]}</div><div class="message-meta"><span class="sentiment-badge {badge_class}">{emoji} {direction}</span><span style="margin-left: 1rem;">You • {msg.get("timestamp", "")[:16]}</span></div></div>', unsafe_allow_html=True)
                st.markdown(f'<div class="bot-message"><div>{msg["bot"]}</div><div class="message-meta">AI Assistant • {msg.get("timestamp", "")[:16]}</div></div>', unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)
    
    with col2:
        st.markdown("### 📊 Sentiment Analysis")
        messages = st.session_state.chatbot.conversation.messages
        if messages:
            sentiments = [m["sentiment"] for m in messages if m.get("sentiment")]
            if sentiments:
                pos = sum(1 for s in sentiments if s["direction"] == "Positive")
                neg = sum(1 for s in sentiments if s["direction"] == "Negative")
                neu = sum(1 for s in sentiments if s["direction"] == "Neutral")
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.markdown(f'<div class="metric-card"><div class="metric-value">{pos}</div><div class="metric-label">😊 Positive</div></div>', unsafe_allow_html=True)
                with c2:
                    st.markdown(f'<div class="metric-card"><div class="metric-value">{neg}</div><div class="metric-label">😞 Negative</div></div>', unsafe_allow_html=True)
                with c3:
                    st.markdown(f'<div class="metric-card"><div class="metric-value">{neu}</div><div class="metric-label">😐 Neutral</div></div>', unsafe_allow_html=True)
                
                st.markdown("<br>**Sentiment Trend**", unsafe_allow_html=True)
                scores = [s["compound_score"] for s in sentiments]
                fig = go.Figure()
                fig.add_trace(go.Scatter(y=scores, mode="lines+markers", line=dict(color="#4f46e5", width=3), marker=dict(size=8, color="#4f46e5"), fill='tozeroy', fillcolor='rgba(79, 70, 229, 0.1)', name="Sentiment Score"))
                fig.update_layout(paper_bgcolor="white", plot_bgcolor="white", font=dict(color="#2d3748", size=11), height=250, margin=dict(l=20, r=20, t=20, b=20), yaxis=dict(range=[-1, 1], gridcolor="#e2e8f0", zerolinecolor="#a0aec0", title="Sentiment"), xaxis=dict(gridcolor="#e2e8f0", title="Message #"), showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
                
                if st.session_state.show_conversation_analysis:
                    st.markdown("---\n#### 📋 Full Analysis")
                    overall_analysis = st.session_state.chatbot.analyze_conversation()
                    st.markdown(f'<div style="background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%); color: white; padding: 1.5rem; border-radius: 12px; text-align: center; margin: 1rem 0;"><div style="font-size: 3rem;">{overall_analysis.get("overall_mood_emoji", "😐")}</div><div style="font-size: 1.5rem; font-weight: 700; margin: 0.5rem 0;">{overall_analysis.get("overall_mood", "Neutral")}</div><div style="font-size: 0.9rem; opacity: 0.9;">Average Sentiment: {overall_analysis.get("average_sentiment", 0):.2f}</div></div>', unsafe_allow_html=True)
                    st.markdown("**💡 Key Insights**")
                    for insight in overall_analysis.get('key_insights', []):
                        st.markdown(f"• {insight}")
        else:
            st.markdown('<div class="analysis-empty-state"><div class="empty-state-icon">📊</div><p>Send a message to see analysis</p></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    if prompt := st.chat_input("Type your message here...", disabled=st.session_state.conversation_complete):
        st.session_state.show_conversation_analysis = False
        if is_end_message(prompt):
            sentiment = st.session_state.chatbot.analyze_user_message(prompt)
            bot = "Thank you for chatting! This conversation has been saved. Feel free to start a new conversation anytime. 👋"
            st.session_state.chatbot.conversation.add_message(prompt, bot, sentiment)
            if save_current_conversation():
                st.success("✅ Conversation saved automatically!")
        else:
            sentiment = st.session_state.chatbot.analyze_user_message(prompt)
            bot = st.session_state.chatbot.get_bot_response(prompt)
            st.session_state.chatbot.conversation.add_message(prompt, bot, sentiment)
        st.rerun()