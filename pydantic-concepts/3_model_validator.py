from pydantic import BaseModel, model_validator, EmailStr

class Patient(BaseModel):
    name: str
    email: EmailStr
    age: int
    weight: float
    married: bool
    allergies: list[str]
    contact_details: dict[str, str]

    @model_validator(mode='after')
    def validate_emergency_contact(cls, model):
        if model.age>60 and 'emergency' not in model.contact_details:
            raise ValueError("Emergency contact is required for patients over 60")
        return model

def update_patient_data(patient: Patient):
    patient.name = patient.name.upper()
    patient.age = patient.age + 1
    patient.allergies = patient.allergies + ["penicillin", "latex"]
    print(patient.name)
    print(patient.age)
    print(patient.allergies)
    print(patient.contact_details)
    print('updated patient data')

patient_info = { 'name': 'John Doe', 'email': 'john.doe@yahoo.com', 'age': 60, "weight": 77.0, "married": True, "allergies": ["penicillin", "latex"], "contact_details": {"phone": "1234567890"}}

patient1 = Patient(**patient_info)

update_patient_data(patient1)