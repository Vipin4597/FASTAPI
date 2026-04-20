from pydantic import BaseModel

class Address(BaseModel):
    city: str
    state: str
    pincode: str

class Patient(BaseModel):
    name: str
    gender: str
    age: int
    address: Address

address_dict = { 'city': 'Guwahati', 'state': 'Assam', 'pincode': '781022'}

address1 = Address(**address_dict)

patient_dict = { 'name': 'John Doe', 'gender': 'male', 'age': 40, 'address': address1}

patient1 = Patient(**patient_dict)

temp = patient1.model_dump(exclude=['address'])
temp_json = patient1.model_dump_json(exclude=['address'])
print(temp)
print(type(temp))
print(temp_json)
print(type(temp_json))

