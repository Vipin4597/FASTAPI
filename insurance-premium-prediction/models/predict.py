import pickle
import pandas as pd

with open('models/model.pkl', 'rb') as f:
    model = pickle.load(f)

MODEL_VERSION = "1.0.0"

class_labels = model.classes_.tolist()

def predict_output(user_input: dict):
    input_df = pd.DataFrame([user_input])
    output=model.predict(input_df)[0]
    confidence = model.predict_proba(input_df)[0].max()
    class_probs = dict(zip(class_labels, map(lambda x: round(x, 2), model.predict_proba(input_df)[0])))
    return output, confidence, class_probs