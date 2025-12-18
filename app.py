from flask import Flask, render_template, request, jsonify, g
import joblib
import sqlite3
import os
import re
import nltk
from newspaper import Article
nltk.download('stopwords')
from nltk.corpus import stopwords

app = Flask(__name__)
MODEL_DIR = 'model'
TFIDF_PATH = os.path.join(MODEL_DIR, 'tfidf.joblib')
NB_PATH = os.path.join(MODEL_DIR, 'nb_model.joblib')
DB_PATH = 'history.db'

tfidf = joblib.load(TFIDF_PATH)
nb = joblib.load(NB_PATH)

INDO_STOPWORDS = set(stopwords.words('indonesian'))

def preprocess(text):
    text = text.lower()
    text = re.sub(r'http\S+|www.\S+', ' ', text)
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    tokens = [w for w in text.split() if w not in INDO_STOPWORDS]
    return " ".join(tokens)

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DB_PATH)
    return db

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
    CREATE TABLE IF NOT EXISTS checks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        text TEXT,
        label TEXT,
        prob REAL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    conn.commit()
    conn.close()

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/check')
def index():
    return render_template('index.html')

@app.route('/statistik')
def statistik_page():
    return render_template('statistik.html')

@app.route('/api/check', methods=['POST'])
def api_check():
    data = request.json
    text = data.get('text','').strip()
    url = data.get('url','').strip()

    if url:
        try:
            article = Article(url, language='id')
            article.download()
            article.parse()
            text = article.text
        except Exception as e:
            return jsonify({'error': f'gagal ambil berita dari URL: {str(e)}'}), 400

    if not text:
        return jsonify({'error':'tidak ada teks untuk dicek'}), 400

    clean = preprocess(text)
    vec = tfidf.transform([clean])
    pred = nb.predict(vec)[0]
    probs = nb.predict_proba(vec)[0]

    labels = nb.classes_
    prob = float(probs[list(labels).index(pred)])

    db = get_db()
    c = db.cursor()
    c.execute('INSERT INTO checks (text, label, prob) VALUES (?,?,?)', (text[:500], pred, prob))
    db.commit()

    return jsonify({'label': pred, 'probability': prob, 'source': 'url' if url else 'text'})

@app.route('/history')
def history():
    db = get_db()
    c = db.cursor()
    c.execute('SELECT id, text, label, prob, created_at FROM checks ORDER BY created_at DESC LIMIT 100')
    rows = c.fetchall()
    items = [{'id':r[0],'text':r[1],'label':r[2],'prob':r[3],'created_at':r[4]} for r in rows]
    return jsonify(items)

if __name__ == '__main__':
    if not os.path.exists(MODEL_DIR):
        os.makedirs(MODEL_DIR)
    init_db()
    app.run(debug=True, port=5000)