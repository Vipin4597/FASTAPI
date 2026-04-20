from pydantic import BaseModel, Field, field_validator, EmailStr
from typing import Annotated

class Patient(BaseModel):
    name: str
    email: EmailStr
    age: int
    weight: float
    married: bool
    allergies: list[str]
    contact_details: dict[str, str]

    @field_validator('email')
    @classmethod
    def email_validator(cls, value):
        valid_domains = ['gmail.com', 'yahoo.com', 'hotmail.com']
        domain_name = value.split('@')[-1]

        if domain_name not in valid_domains:
            raise ValueError(f"Invalid email domain: {domain_name}")
        return value


    @field_validator('name')
    @classmethod
    def transform_name(cls, value):
        return value.upper()

    @field_validator('age', mode='before')
    @classmethod
    def validate_age(cls, value):
        if 0<value<100:
            return value
        else:
            raise ValueError("Age must be between 0 and 100")

    



def update_patient_data(patient: Patient):
    print(patient.email)
    print(patient.name)
    print(patient.age)
    print(patient.weight)
    print(patient.married)
    print(patient.allergies)
    print(patient.contact_details)
    print('updated patient data')

patient_info = { 'name': 'John Doe', 'email': 'john.doe@yahoo.com', 'age': '40', "weight": 77.0, "married": True, "allergies": ["penicillin", "latex"], "contact_details": {"phone": "1234567890"}}

patient1 = Patient(**patient_info)

update_patient_data(patient1)