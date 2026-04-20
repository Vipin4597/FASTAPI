from pydantic import BaseModel, Field, computed_field, field_validator
from typing import Annotated, Literal
from config.city_tier import tier_1_cities, tier_2_cities


#pydantic model to validate the incoming data
class UserInput(BaseModel):
    age: Annotated[int, Field(..., description="The age of the user", gt=0, lt=120)]
    weight: Annotated[float, Field(..., description="The weight of the patient", gt=0)]
    height: Annotated[float, Field(..., gt=0, lt=2.5)]
    income_lpa: Annotated[float, Field(..., description="The income of the user in lakhs per annum", gt=0)]
    smoker: Annotated[bool, Field(..., description="Whether the user is a smoker or not")]
    city: Annotated[str, Field(..., description="The city of the patient", example="Guwahati")]
    occupation: Annotated[Literal['student', 'unemployed', 'private_job', 'goverment_job', 'business_owner', 'freelancer', 'retired'], Field(..., description="The occupation of the user", example="private job")]

    @field_validator('city')
    @classmethod
    def normalize_city(cls, value):
        value = value.strip()
        value = value.title()
        return value

    @computed_field
    @property
    def bmi(self) -> float:
        return self.weight / (self.height ** 2)

    @computed_field
    @property
    def lifestyle_risk(self) -> str:
        if self.smoker and self.bmi >30:
            return "high"
        elif self.smoker or  self.bmi >27:
            return "medium"
        else:
            return "low"

    @computed_field
    @property
    def age_group(self) -> str:
        if self.age < 25:
            return "young"
        elif self.age < 45:
            return "adult"
        elif self.age < 60:
            return "middle_aged"
        else:
            return "senior"

    @computed_field
    @property
    def city_tier(self) -> int:
        if self.city in tier_1_cities:
            return 1
        elif self.city in tier_2_cities:
            return 2
        else:
            return 3