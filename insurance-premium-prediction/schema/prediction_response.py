from pydantic import BaseModel, Field
from typing import Annotated

class PredictionResponse(BaseModel):
    predicted_category: Annotated[str, Field(..., description="The predicted category of the user", example="Low")]
    confidence: Annotated[float, Field(..., description="The confidence of the prediction", example=0.95)]
    class_probs: Annotated[dict[str, float], Field(..., description="The class probabilities of the prediction", example={"Low": 0.95, "Medium": 0.05, "High": 0.0})]

    