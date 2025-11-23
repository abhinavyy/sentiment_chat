# Emotion AI – Sentiment Analysis Chatbot

A chat-based sentiment analysis application built using **Streamlit**, providing real‑time emotional analysis and a clean conversation UI.

---
<img width="2879" height="1466" alt="Screenshot 2025-11-23 145912" src="https://github.com/user-attachments/assets/936e177e-1418-43b0-aed8-d46a9b6a2480" />
<img width="2879" height="1466" alt="Screenshot 2025-11-23 145912" src="https://github.com/user-attachments/assets/515a29d3-7090-4207-a098-263c8582dede" />


## 🚀 How to Run the Project

Follow these steps to run the Emotion AI Chatbot on your local machine:

---

## 1️⃣ **Clone the Repository**

```bash
git clone https://github.com/abhinavyy/sentiment_chat.git
```

---

## 2️⃣ **Create a Virtual Environment (Recommended)**

### 💻 Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

### 🍏 macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 3️⃣ **Install Dependencies**

Make sure your `requirements.txt` is inside the project.

```bash
pip install -r requirements.txt
```

---

## 4️⃣ **Navigate to the `web_page` Folder**

```bash
cd web_page
```

## 5️⃣ **Run the Streamlit App****

```bash
streamlit run app.py  # Start the Streamlit server
```

Streamlit will open automatically in your browser (usually at):

```
http://localhost:8501/
```

---

## 🧠 Project Structure

```
web_page
|  │── app.py
|  │── chatbot.py
|  │──conversation.py
|  │──sentiment_analyzer.py
|
│──data
│── assets
│── requirements.txt

```

---

## 📌 Features

✔ Clean chat interface
✔ Message‑level sentiment badges
✔ Emotion trend graph
✔ Positive/negative/neutral counters

---

## 🤖 Commands Summary

| Task                      | Command                           |
| ------------------------- | --------------------------------- |
| Activate venv (Windows)   | `venv\Scripts\activate`           |
| Activate venv (Mac/Linux) | `source venv/bin/activate`        |
| Install dependencies      | `pip install -r requirements.txt` |
| Run Streamlit app         | `streamlit run app.py`            |

---

## 📝 Notes

* Ensure you have **Python 3.9+** installed.
* Install missing packages manually if needed.
* If Streamlit doesn't auto-open, open the URL manually.

---
