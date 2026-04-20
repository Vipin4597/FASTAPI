from fastapi import FastAPI, Path, HTTPException, Query, Body  # pyright: ignore[reportMissingImports]
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field # pyright: ignore[reportMissingImports]
from typing import Annotated, Literal,Optional
import json

app = FastAPI()

class Patient(BaseModel):
    id: Annotated[str, Field(..., description="The ID of the patient in the DB", example="P001")]
    name: Annotated[str, Field(..., description="The name of the patient", example="John Doe")]
    city: Annotated[str, Field(..., description="The city of the patient", example="Guwahati")]
    age: Annotated[int, Field(..., description="The age of the patient", gt=0, lt=120)]
    gender: Annotated[Literal['male', 'female', 'other'], Field(..., description="The gender of the patient", example="male")]
    height: Annotated[float, Field(..., description="The height of the patient in meters", example=1.75, gt=0)]
    weight: Annotated[float, Field(..., description="The weight of the patient in kilograms", example=70.0, gt=0)]

    @computed_field
    @property
    def bmi(self) -> float:
        return self.weight / (self.height ** 2)

    @computed_field
    @property
    def verdict(self) -> Literal['Underweight', 'Normal', 'Overweight', 'Obese']:
        if self.bmi < 18.5:
            return 'Underweight'
        elif self.bmi < 25:
            return 'Normal'
        elif self.bmi < 30:
            return 'Overweight'
        else:
            return 'Obese'


class PatientUpdate(BaseModel):
    name: Annotated[Optional[str], Field(default=None,description="The name of the patient", example="John Doe")]
    city: Annotated[Optional[str], Field(default=None, description="The city of the patient", example="Guwahati")]
    age: Annotated[Optional[int], Field(default=None, description="The age of the patient", gt=0, lt=120)]
    gender: Annotated[Optional[Literal['male', 'female', 'other']], Field(default=None, description="The gender of the patient", example="male")]
    height: Annotated[Optional[float], Field(default=None, description="The height of the patient in meters", example=1.75, gt=0)]
    weight: Annotated[Optional[float], Field(default=None, description="The weight of the patient in kilograms", example=70.0, gt=0)]

def load_data():
    with open('patients.json', 'r') as f:
        data = json.load(f)
    return data

def save_data(data):
    with open('patients.json', 'w') as f:
        json.dump(data, f)
    return data

@app.get("/")
def hello():
    return {"message": "Patient management system API"}


@app.get('/about')
def about():
    return {"message": "A fully functional API to manage your patient records"}


@app.get('/view')
def view():
    data = load_data()
    return data


# view a specific patient, example: http://127.0.0.1:8000/patient/P001 (path paramter is used to get the patient id)
@app.get('/patient/{patient_id}')
def view_patient(patient_id: str = Path(..., description="The ID of the patient in the DB", example="P001")):
    # load all the patients
    data = load_data()
    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail="Patient not found")

@app.get('/sort')
def sort_patients(sort_by: str = Query(..., description="sort on the basis of weight height and bmi"), order: str = Query('asc', description="sort in ascending or descending order")):
    valid_fields = ['weight', 'height', 'bmi']
    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f"Invalid fiels select from  {valid_fields}")

    if order not in ['asc', 'desc']:
        raise HTTPException(status_code=400, detail="Invalid order select from asc or desc")

    data = load_data()

    sort_order = True if order == 'asc' else False
    sorted_data = sorted(data.values(), key=lambda x: x.get(sort_by,0), reverse=order == sort_order)
    return sorted_data

@app.post('/create')
def create_patient(patient: Patient):

    #load existing data
    data = load_data()

    #check if the patient already exists
    if patient.id in data:
        raise HTTPException(status_code=400, detail="Patient already exists")

    #new patient add to the database
    data[patient.id] = patient.model_dump(exclude=['id'])   # patient.model_dump() is used to convert the patient object(pydantic model) to a dictionary

    #save into json file
    save_data(data)
    return JSONResponse(content={"message": "Patient created successfully"}, status_code=201)

@app.put('/edit/{patient_id}')
def update_patient(patient_id: str = Path(..., description="The ID of the patient in the DB", example="P001"), patient_update: PatientUpdate = Body(..., description="The patient data to update")):  # pyright: ignore[reportUndefinedVariable]
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")

    existing_patient_info = data[patient_id]

    updated_patient_info = patient_update.model_dump(exclude_unset=True)  # exclude_unset=True is used to exclude the fields that are not set in the patient_update object
    for key, value in updated_patient_info.items():
        existing_patient_info[key] = value

    #existing_patient_info is a dictionary, so we need to convert it to a pydantic object, in order to  update the bmi and verdict fields
    existing_patient_info['id'] = patient_id
    patient_pydantic_obj = Patient(**existing_patient_info)

    #convert the pydantic object to a dictionary, in order to update the data in the json file
    existing_patient_info = patient_pydantic_obj.model_dump(exclude=['id'])

    data[patient_id] = existing_patient_info
    save_data(data)
    return JSONResponse(content={"message": "Patient updated successfully"}, status_code=200)


@app.delete('/delete/{patient_id}')
def delete_patient(patient_id: str = Path(..., description="The ID of the patient in the DB", example="P001")):
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")

    del data[patient_id]
    save_data(data)
    return JSONResponse(content={"message": "Patient deleted successfully"}, status_code=200)

@app.delete('/delete_all')
def delete_all_patients():
    data = load_data()
    data.clear()
    save_data(data)
    return JSONResponse(content={"message": "All patients deleted successfully"}, status_code=200)