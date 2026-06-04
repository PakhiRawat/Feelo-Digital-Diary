import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), "Model"))
from flask import Flask, render_template, request, redirect, url_for
from model_loader import EmotionModel
from datetime import datetime
import pymongo
from deep_translator import GoogleTranslator

app = Flask(__name__)

# ---------------- LOAD MODEL ----------------
emotion_model = EmotionModel()

# ---------------- MONGODB ----------------
client = pymongo.MongoClient("mongodb://localhost:27017/")
db = client["digital_diary"]
entries = db["entries"]

# ---------------- HOME ----------------
@app.route('/')
def index():
    recent_entries = list(entries.find().sort("_id", -1).limit(3))

    return render_template(
        'index.html',
        recent_entries=recent_entries
    )

# ---------------- SAVE ENTRY ----------------
@app.route('/save', methods=['POST'])
def save():
    
    text = request.form.get('diary_text')

    # Translate Hindi -> English automatically
    translated_text = GoogleTranslator(
        source='auto',
        target='en'
    ).translate(text)
    
    # Predict emotions
    top_emotions = emotion_model.predict_emotions(
        translated_text,
        top_k=2
    )

    # Filter weak predictions
    filtered_emotions = []

    for emo, score in top_emotions:
        if score > 0.50:
            filtered_emotions.append((emo, score))

    # Fallback if nothing passes threshold
    if not filtered_emotions:
        filtered_emotions = top_emotions[:1]

    # Store data
    data = {
        "text": text,
        "translated_text": translated_text,
        "date": datetime.now().strftime("%Y-%m-%d"),
        "emotions": [e[0] for e in filtered_emotions],
        "scores": {
            e[0]: float(e[1])
            for e in filtered_emotions
        }
    }

    entries.insert_one(data)

    return redirect(url_for('index'))

# ---------------- TODO PAGE ----------------
@app.route('/todo')
def todo():
    return render_template('todo.html')

# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():

    all_entries = list(entries.find())

    emotion_counts = {}
    heatmap_data = {}
    line_data = {}

    # Emotion scoring for trend line
    emotion_map = {
        "joy": 3,
        "love": 3,
        "surprise": 2,
        "neutral": 1,
        "sadness": -2,
        "fear": -2,
        "anger": -3
    }

    # ---------------- PROCESS DATA ----------------
    for entry in all_entries:

        date = entry.get("date")
        emotions = entry.get("emotions", [])
        scores = entry.get("scores", {})

        # Emotion distribution
        for emo in emotions:
            emotion_counts[emo] = emotion_counts.get(emo, 0) + 1

        # Heatmap intensity
        if date:
            total_score = sum(scores.values())

            heatmap_data[date] = (
                heatmap_data.get(date, 0)
                + total_score
            )

        # Line chart trend
        if date and emotions:

            dominant_emotion = emotions[0]

            score = emotion_map.get(
                dominant_emotion,
                0
            )

            line_data[date] = score

    # ---------------- TOP EMOTIONS ----------------
    sorted_emotions = sorted(
        emotion_counts.items(),
        key=lambda x: x[1],
        reverse=True
    )

    top_emotions = sorted_emotions[:3]

    # ---------------- CHART DATA ----------------
    labels = list(emotion_counts.keys())
    values = list(emotion_counts.values())

    heatmap_dates = list(heatmap_data.keys())
    heatmap_values = list(heatmap_data.values())

    line_labels = list(line_data.keys())
    line_values = list(line_data.values())

    return render_template(
        'dashboard.html',
        labels=labels,
        values=values,
        top_emotions=top_emotions,
        heatmap_dates=heatmap_dates,
        heatmap_values=heatmap_values,
        line_labels=line_labels,
        line_values=line_values
    )

# ---------------- ENTRIES PAGE ----------------
@app.route('/entries')
def entries_page():

    all_entries = list(
        entries.find().sort("_id", -1)
    )

    return render_template(
        'entries.html',
        entries=all_entries
    )

# ---------------- SETTINGS PAGE ----------------
@app.route('/settings')
def settings():
    return render_template('settings.html')

# ---------------- RUN APP ----------------
if __name__ == '__main__':
    app.run(
        debug=True,
        use_reloader=False
    )