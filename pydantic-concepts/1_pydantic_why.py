from pydantic import BaseModel, EmailStr, AnyUrl, Field # pyright: ignore[reportMissingImports]
from typing import Optional, Annotated

# --- Pydantic Notes ---
# 1. By default, all fields are REQUIRED in Pydantic.
#
# 2. Pydantic coerces types by default:
#    e.g. age: int will accept "40" (string) and convert it to 40 (int).
#    Use strict mode (ConfigDict(strict=True)) to reject such coercions.
#
# 3. Optional[X] vs default value:
#    - Optional[X]        → widens the type to accept None, but field is still REQUIRED.
#    - X = <default>      → makes field optional (can be omitted), but does NOT accept None.
#    - Optional[X] = None → field is optional AND accepts None (the most common combo).
#
# 4. Summary table:
#    | Declaration              | Accepts None? | Can omit field?       |
#    |--------------------------|---------------|-----------------------|
#    | married: bool            | No            | No                    |
#    | married: bool = False    | No            | Yes (defaults False)  |
#    | married: Optional[bool]  | Yes           | No (still required)   |
#    | married: Optional[bool] = None | Yes     | Yes (defaults None)   |
#
# 5. Don't give default values to all fields just to make them optional.
#    Use Optional[X] = None when None means "not provided / unknown".
#    A plain default (e.g. age: int = 0) hides whether the user actually passed a value.
# ----------------------

#schema for the patient data
#by default all the fields are required in pydantic
class Patient(BaseModel):
    # name: str = Field(..., description="The name of the patient", min_length=3, max_length=100)
    name: Annotated[str, Field(..., description="The name of the patient", min_length=3, max_length=100)]
    email: EmailStr
    linkedin_profile: AnyUrl
    age: Annotated[int, Field(..., description="The age of the patient in years", gt=0, lt=100, strict=False)]
    weight: float = Field(..., description="The weight of the patient in kg", gt=0)
    # married: Optional[bool] = None
    married: Annotated[bool, Field(default=None, description="The marital status of the patient")]
    allergies: Annotated[Optional[list[str]], Field(default=None, description="The allergies of the patient")]
    contact_details: dict[str, str] = None

def insert_patient_data(patient: Patient):
    print(patient.name)
    print(patient.age)
    print(patient.allergies)
    # print(type(patient.age))

def update_patient_data(patient: Patient):
    patient.name = "Jane Doe"
    patient.age = 35
    print(patient.name)
    print(patient.age)
    # print(type(patient.age))

patient_info = { 'name': 'John Doe', 'email': 'john.doe@example.com', 'linkedin_profile': 'https://www.linkedin.com/in/john-doe-1234567890', 'age': 40, "weight": 77.0, "married": True, "contact_details": {"phone": "1234567890"}}

patient1 = Patient(**patient_info)

insert_patient_data(patient1)

update_patient_data(patient1)