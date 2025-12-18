# train_model.py
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import joblib
import re
import nltk
import sys

nltk.download('stopwords')
from nltk.corpus import stopwords
INDO_STOPWORDS = set(stopwords.words('indonesian'))

def preprocess(text):
    # lowercase
    text = text.lower()
    # hapus url
    text = re.sub(r'http\S+|www.\S+', ' ', text)
    # hapus non alpha numeric
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    # hapus extra spaces
    text = re.sub(r'\s+', ' ', text).strip()
    # remove stopwords sederhana
    tokens = [w for w in text.split() if w not in INDO_STOPWORDS]
    return " ".join(tokens)

def main(csv_path='data/dataser_2.csv'):
    df = pd.read_csv(csv_path)
    df = df.dropna(subset=['text','label'])
    df['clean'] = df['text'].astype(str).apply(preprocess)

    X = df['clean']
    y = df['label']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    tfidf = TfidfVectorizer(max_features=10000, ngram_range=(1,2))
    X_train_tfidf = tfidf.fit_transform(X_train)
    X_test_tfidf = tfidf.transform(X_test)

    nb = MultinomialNB(alpha=0.5)
    nb.fit(X_train_tfidf, y_train)

    preds = nb.predict(X_test_tfidf)
    print("Accuracy:", accuracy_score(y_test, preds))
    print(classification_report(y_test, preds))

    # simpan model dan vectorizer
    joblib.dump(tfidf, 'model/tfidf.joblib')
    joblib.dump(nb, 'model/nb_model.joblib')
    print("Model disimpan di folder model/")

if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else 'data/dataser_2.csv'
    main(path)
