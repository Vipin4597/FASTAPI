from fastapi import FastAPI
from fastapi.responses import JSONResponse
from schema.user_input import UserInput
from models.predict import predict_output, MODEL_VERSION
from schema.prediction_response import PredictionResponse

# model.pkl must be loaded with the same scikit-learn major.minor as training
# (e.g. 1.6.1). Newer sklearn changes internal types and unpickling fails.
# See requirements-ml.txt


app = FastAPI()


#human readable endpoints
@app.get('/')
def home():
    return JSONResponse(content={"message": "Welcome to the Insurance Premium Prediction API"}, status_code=200)

#machine readable endpoints
@app.get('/health')
def health_check():
    return JSONResponse(content={"message": "API is running", "model_version": MODEL_VERSION}, status_code=200)

@app.post('/predict', response_model=PredictionResponse)
def predict_premium(data: UserInput):
    user_input = {
        'bmi' : data.bmi,
        'age_group' : data.age_group,
        'lifestyle_risk': data.lifestyle_risk,
        'city_tier': data.city_tier,
        'income_lpa': data.income_lpa,
        'occupation': data.occupation
    }

    try:
        prediction = predict_output(user_input)
        return JSONResponse(content={"prediction": prediction[0], "confidence": prediction[1], "class_probs": prediction[2]}, status_code=200)
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)