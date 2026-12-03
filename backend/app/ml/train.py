from pathlib import Path
import random
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
import joblib

ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = ROOT / "models"
MODEL_DIR.mkdir(exist_ok=True)

examples = {
 "IT Support": ["wifi is not connecting in the lab", "my computer is not starting", "software installation failed", "printer is not working", "campus network keeps disconnecting"],
 "Fees & Accounts": ["my tuition fee payment is pending", "payment was deducted but receipt is missing", "I need my fee receipt", "how can I pay semester fees", "wrong amount shown in fee account"],
 "Academics": ["I need my exam timetable", "please explain attendance shortage", "how do I register for a subject", "internal marks are incorrect", "I have a question about assignment submission"],
 "Administration": ["I need a bonafide certificate", "how to update my address", "I need a student ID card", "where can I submit an application", "I need an official letter"],
 "Student Portal": ["I cannot log into the student portal", "the portal page is not loading", "I forgot my portal password", "my profile is not updating", "hall ticket download is failing"]
}
priority_examples = {
 "High": ["exam starts soon and portal is unavailable", "payment deducted but exam registration blocked", "urgent cannot access exam hall ticket", "campus network outage during online exam"],
 "Medium": ["fee receipt not available", "unable to update student profile", "assignment submission page has an error", "printer is not working"],
 "Low": ["where can I find the handbook", "please share office timings", "how do I request a certificate", "need general information"]
}

def make_rows(mapping, label):
    rows=[]
    for category, texts in mapping.items():
        for text in texts:
            rows.append({"text":text, label:category})
            rows.append({"text":f"Please help me, {text}", label:category})
    return rows

def main():
    random.seed(42)
    cat = pd.DataFrame(make_rows(examples, "label"))
    pri = pd.DataFrame(make_rows(priority_examples, "label"))
    for df, filename in [(cat,"category_model.joblib"),(pri,"priority_model.joblib")]:
        x_train,x_test,y_train,y_test=train_test_split(df.text,df.label,test_size=.25,random_state=42,stratify=df.label)
        model=Pipeline([("tfidf",TfidfVectorizer(ngram_range=(1,2), max_features=5000)),
                        ("clf",LogisticRegression(max_iter=1000,class_weight="balanced"))])
        model.fit(x_train,y_train)
        print(filename, classification_report(y_test,model.predict(x_test),zero_division=0))
        joblib.dump(model, MODEL_DIR/filename)
    print("Models saved to", MODEL_DIR)

if __name__ == "__main__":
    main()
