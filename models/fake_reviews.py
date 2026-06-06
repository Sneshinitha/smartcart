# fake_reviews.py  — Fake Review Detection Model
import pandas as pd
import pickle
import os
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

MODEL_PATH = 'models/saved_model.pkl'

def train():
    """
    Trains the fake review detection model.
    Run this ONCE. After training, use check_reviews() to predict.
    """
    print("Step 1: Loading dataset...")
    df = pd.read_csv('data/reviews.csv')

    print(f"  Dataset shape: {df.shape}")
    print(f"  Columns found: {list(df.columns)}")

    # ── Find the correct column names ──
    # The dataset may use different column names
    # Try common variations:
    text_col   = None
    label_col  = None

    for col in df.columns:
        if col.lower() in ['text_', 'text', 'review', 'review_text', 'reviewtext']:
            text_col = col
        if col.lower() in ['label', 'category', 'fake', 'class']:
            label_col = col

    if not text_col or not label_col:
        print(f"ERROR: Could not find text/label columns.")
        print(f"Available columns: {list(df.columns)}")
        print("Update text_col and label_col manually in the code above.")
        return

    print(f"  Using text column: '{text_col}'")
    print(f"  Using label column: '{label_col}'")
    print(f"  Label values: {df[label_col].unique()}")

    # ── Prepare Data ──
    X = df[text_col].fillna('').astype(str)

    # Map labels to numbers: 1=Real, 0=Fake
    # Common label formats: OR/CG  or  REAL/FAKE  or  1/0
    label_map = {
        'OR': 1, 'CG': 0,           # Original vs Computer Generated
        'REAL': 1, 'FAKE': 0,       # Real vs Fake
        'real': 1, 'fake': 0,
        '__label__1': 1, '__label__2': 0,
        1: 1, 0: 0
    }
    y = df[label_col].map(label_map)

    # Drop any rows where mapping failed
    mask = y.notna()
    X, y = X[mask], y[mask]
    print(f"  Valid samples after mapping: {len(X)}")

    # ── Split into Training (80%) and Testing (20%) ──
    print("\nStep 2: Splitting data...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"  Training samples: {len(X_train)}")
    print(f"  Testing samples:  {len(X_test)}")

    # ── Convert Text to Numbers (TF-IDF) ──
    # Computers can't understand words — we turn them into numbers.
    # TF-IDF gives each word a score based on how important/unique it is.
    print("\nStep 3: Converting text to numbers (TF-IDF)...")
    vectorizer = TfidfVectorizer(
        max_features=5000,      # use top 5000 most important words
        stop_words='english',   # ignore common words: the, is, and, etc.
        ngram_range=(1, 2)      # consider both single words AND word pairs
    )
    X_train_v = vectorizer.fit_transform(X_train)
    X_test_v  = vectorizer.transform(X_test)
    print(f"  Feature matrix shape: {X_train_v.shape}")

    # ── Train the Model ──
    print("\nStep 4: Training Logistic Regression model...")
    model = LogisticRegression(max_iter=1000, C=1.0)
    model.fit(X_train_v, y_train)

    # ── Evaluate ──
    predictions = model.predict(X_test_v)
    accuracy = accuracy_score(y_test, predictions)
    print(f"\n✅ Model Accuracy: {accuracy*100:.1f}%")
    print("\nDetailed Report:")
    print(classification_report(y_test, predictions, target_names=['Fake', 'Real']))

    # ── Save the Model ──
    print("\nStep 5: Saving model...")
    with open(MODEL_PATH, 'wb') as f:
        pickle.dump((vectorizer, model), f)
    print(f"✅ Model saved to {MODEL_PATH}")
    print("\nDone! Now you can use check_reviews() to detect fake reviews.")

def check_reviews(reviews_list):
    """
    Takes a list of review strings.
    Returns: (results_list, trust_score)
    trust_score is 0-100 (higher = more real reviews)
    """
    if not os.path.exists(MODEL_PATH):
        print("Model not found! Run train() first.")
        return [], 50

    with open(MODEL_PATH, 'rb') as f:
        vectorizer, model = pickle.load(f)

    # Convert reviews to numbers
    reviews_v   = vectorizer.transform(reviews_list)
    predictions = model.predict(reviews_v)
    probas      = model.predict_proba(reviews_v)

    results = []
    for review, pred, prob in zip(reviews_list, predictions, probas):
        results.append({
            'review_preview': review[:80] + '...' if len(review) > 80 else review,
            'verdict':        '✅ REAL' if pred == 1 else '⚠️ FAKE',
            'confidence':     f"{max(prob)*100:.0f}%"
        })

    # Trust Score: % of reviews that are real
    real_count  = int(sum(predictions))
    trust_score = int((real_count / len(predictions)) * 100)

    return results, trust_score


# ── RUN THIS TO TRAIN ──
if __name__ == '__main__':
    train()