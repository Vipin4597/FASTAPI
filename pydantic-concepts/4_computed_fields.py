from pydantic import BaseModel, computed_field, EmailStr, computed_field
from typing import Annotated

class Patient(BaseModel):
    name: str
    email: EmailStr
    age: int
    weight: float
    height: float
    married: bool
    allergies: list[str]
    contact_details: dict[str, str]

    @computed_field
    @property
    def calcualte_bmi(self) -> float:
        bmi = self.weight / (self.height ** 2)
        return bmi


def update_patient_data(patient: Patient):
    print(patient.calcualte_bmi)
    print('updated patient data')

patient_info = { 'name': 'John Doe', 'email': 'john.doe@yahoo.com', 'age': 40, "weight": 77.0, "height": 1.75, "married": True, "allergies": ["penicillin", "latex"], "contact_details": {"phone": "1234567890"}}

patient1 = Patient(**patient_info)

update_patient_data(patient1)