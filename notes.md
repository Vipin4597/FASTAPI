# FastAPI & Pydantic — Learning Notes

---

## 1. Pydantic Basics

### What is Pydantic?
Pydantic is a data validation library for Python. You define a schema (a class that inherits from `BaseModel`), and Pydantic automatically validates, coerces, and parses incoming data against that schema.

### BaseModel
```python
from pydantic import BaseModel

class Patient(BaseModel):
    name: str
    age: int
```
- All fields are **required by default**.
- Instantiate with: `Patient(name="John", age=30)` or `Patient(**dict)`.

---

## 2. Type Coercion

Pydantic **coerces types by default**. If the declared type is `int` and you pass `"40"` (string), Pydantic converts it to `40` (int) automatically.

```python
Patient(name="John", age="40")  # age becomes int 40, no error
```

To **disable coercion** and enforce strict types:
```python
from pydantic import BaseModel, ConfigDict

class Patient(BaseModel):
    model_config = ConfigDict(strict=True)
    age: int

Patient(age="40")  # raises ValidationError in strict mode
```

---

## 3. Optional Fields & Default Values

### The difference between `Optional`, plain defaults, and `= None`

| Declaration | Accepts `None`? | Can omit field? |
|---|---|---|
| `age: int` | No | No |
| `age: int = 0` | No | Yes (defaults to `0`) |
| `age: Optional[int]` | Yes | No (still required) |
| `age: Optional[int] = None` | Yes | Yes (defaults to `None`) |

### Key rules
- `Optional[X]` is shorthand for `Union[X, None]` — it widens the **type** to also accept `None`.
- `= <default>` makes the field **optional** (can be omitted when creating the object).
- You need **both** `Optional[X] = None` to make a field truly optional and allow `None` as a value.
- `age: int = None` is **wrong** — the default contradicts the type. Pydantic v2 may raise a validation error.

### Don't default everything
Don't give all fields a default just to make them optional. Use `Optional[X] = None` only when `None` meaningfully represents "not provided / unknown."

---

## 4. Field — Constraints & Metadata

`Field` from Pydantic lets you add constraints and metadata to fields.

```python
from pydantic import BaseModel, Field

class Patient(BaseModel):
    age: int = Field(..., gt=0, lt=100, description="Age in years")
    weight: float = Field(..., gt=0, description="Weight in kg")
    name: str = Field(..., min_length=3, max_length=100)
```

- `...` means the field is required (same as no default).
- `gt`, `lt`, `ge`, `le` — greater than, less than, greater or equal, less or equal.
- `min_length`, `max_length` — for strings and lists.
- `description` — documentation metadata (shown in FastAPI's auto docs).

---

## 5. Annotated — Embedding Constraints in the Type

`Annotated` (from `typing`, Python 3.9+) lets you attach metadata/constraints directly to a type, making it reusable.

```python
from typing import Annotated
from pydantic import Field

Age = Annotated[int, Field(gt=0, lt=100)]

class Patient(BaseModel):
    age: Age   # constraints travel with the type
```

### `Annotated` vs `Field` as default
```python
# Old style — constraint is the default value
age: int = Field(gt=0, lt=100)

# New style — constraint is part of the type annotation
age: Annotated[int, Field(gt=0, lt=100)]
```

Both work, but `Annotated` is preferred in modern Pydantic/FastAPI because:
- The type is **self-describing** and reusable.
- You can still assign a separate default value: `age: Annotated[int, Field(gt=0)] = 25`.

---

## 6. Special Field Types

Pydantic provides built-in types for common formats:

```python
from pydantic import EmailStr, AnyUrl

class Patient(BaseModel):
    email: EmailStr           # validates email format
    linkedin_profile: AnyUrl  # validates any valid URL
```

- `EmailStr` — requires `pydantic[email]` extra (`pip install pydantic[email]`).
- `AnyUrl` — validates HTTP, HTTPS, FTP, and other URL schemes.

---

## 7. Field Validators (`@field_validator`)

Custom validation logic per field using the `@field_validator` decorator.

```python
from pydantic import BaseModel, field_validator

class Patient(BaseModel):
    name: str
    age: int

    @field_validator('name')
    @classmethod
    def transform_name(cls, value):
        return value.upper()   # transform the value

    @field_validator('age', mode='before')
    @classmethod
    def validate_age(cls, value):
        if 0 < value < 100:
            return value
        raise ValueError("Age must be between 0 and 100")
```

### `mode='before'` vs default (`mode='after'`)
- **`mode='after'` (default)** — runs after Pydantic's built-in type parsing. Value is already the correct Python type.
- **`mode='before'`** — runs before type parsing. Value is still raw (e.g. still a string if passed as string). Useful when you need to handle the raw input.

### Rules
- Must be a `@classmethod`.
- Must return the (possibly transformed) value or raise `ValueError`.
- Can validate and transform the value in the same validator.

---

## 8. `typing` Module & `dict` vs `Dict`

### What is `typing`?
The `typing` module was added in Python 3.5 to support type annotations before built-in types could be parameterized. It provided generic versions like `List[int]`, `Dict[str, int]`, `Optional[X]`, etc.

### `dict` vs `Dict`
| | Python version | Import needed? |
|---|---|---|
| `Dict[str, int]` (from `typing`) | 3.5+ | Yes (`from typing import Dict`) |
| `dict[str, int]` (built-in) | 3.9+ | No |

In **Python 3.9+**, built-in types like `dict`, `list`, `tuple`, `set` support generics directly. `typing.Dict`, `typing.List`, etc. are deprecated and exist only for backwards compatibility.

**Prefer built-in types** (`dict`, `list`) in Python 3.9+.

---

## 9. FastAPI Basics

### Creating an app
```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def hello():
    return {"message": "Hello"}
```

Run with: `uvicorn main:app --reload`

FastAPI auto-generates interactive docs at:
- `/docs` — Swagger UI
- `/redoc` — ReDoc

---

## 10. Path Parameters

Used to capture values from the URL path.

```python
from fastapi import FastAPI, Path, HTTPException

@app.get('/patient/{patient_id}')
def view_patient(patient_id: str = Path(..., description="Patient ID", example="P001")):
    data = load_data()
    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail="Patient not found")
```

- `{patient_id}` in the route captures the value from the URL.
- `Path(...)` marks it as required and lets you add description/example for docs.
- `HTTPException` returns proper HTTP error responses.

---

## 11. Query Parameters

Used to capture values from the URL query string (e.g. `?sort_by=weight&order=asc`).

```python
from fastapi import Query

@app.get('/sort')
def sort_patients(
    sort_by: str = Query(..., description="Field to sort by"),
    order: str = Query('asc', description="asc or desc")
):
    ...
```

- `Query(...)` marks as required.
- `Query('asc')` provides a default value, making it optional.
- Query params appear after `?` in the URL and are automatically parsed by FastAPI.

### Path vs Query
| | Path param | Query param |
|---|---|---|
| URL position | `/patient/{id}` | `/sort?sort_by=weight` |
| Required by default | Yes | Depends on default |
| Use case | Identify a resource | Filter/sort/paginate |

---

## 12. HTTPException

Used to return HTTP error responses with a status code and detail message.

```python
from fastapi import HTTPException

raise HTTPException(status_code=404, detail="Patient not found")
raise HTTPException(status_code=400, detail="Invalid input")
```

Common status codes:
- `200` — OK
- `400` — Bad Request (client sent invalid data)
- `404` — Not Found
- `422` — Unprocessable Entity (FastAPI uses this for validation errors automatically)
- `500` — Internal Server Error

---

## 13. Model Validator (`@model_validator`)

`@field_validator` validates a single field. `@model_validator` validates the **entire model at once** — useful when a rule depends on the relationship between multiple fields.

```python
from pydantic import BaseModel, model_validator

class Patient(BaseModel):
    age: int
    contact_details: dict[str, str]

    @model_validator(mode='after')
    def validate_emergency_contact(cls, model):
        if model.age > 60 and 'emergency' not in model.contact_details:
            raise ValueError("Emergency contact is required for patients over 60")
        return model
```

### `mode='before'` vs `mode='after'`
| Mode | When it runs | What you receive |
|---|---|---|
| `mode='before'` | Before field parsing | Raw input (dict/unvalidated data) |
| `mode='after'` | After all fields are validated | A fully validated model instance |

- Use `mode='after'` when you need to **cross-validate fields** (most common).
- Use `mode='before'` when you need to **transform raw input** before any field is parsed.

### `@model_validator` vs `@field_validator`
| | `@field_validator` | `@model_validator` |
|---|---|---|
| Scope | Single field | Entire model |
| Use case | Validate/transform one field | Rules across multiple fields |
| Receives | The field's value | The whole model (in `after` mode) |
| Must return | The (transformed) field value | The model instance |

---

## 14. Computed Fields (`@computed_field`)

`@computed_field` lets you define **read-only properties** that are derived from other fields and are included in the model's output (serialization).

```python
from pydantic import BaseModel, computed_field

class Patient(BaseModel):
    weight: float
    height: float

    @computed_field
    @property
    def bmi(self) -> float:
        return self.weight / (self.height ** 2)

patient = Patient(weight=77.0, height=1.75)
print(patient.bmi)           # 25.14...
print(patient.model_dump())  # includes 'bmi' in output
```

### Key points
- Must use both `@computed_field` AND `@property` decorators together.
- Always annotate the return type (e.g. `-> float`). Pydantic uses it for schema generation.
- The field is **not stored** — it is computed on access from the other fields.
- It is **included in serialization** (`model_dump()`, `model_dump_json()`) automatically.
- It is **read-only** — you cannot set it directly.
- Does not need to be listed in `__init__` — it is derived, not passed in.

### When to use
Use `@computed_field` when a value can always be derived from existing fields and you want it available as part of the model's data (e.g. BMI from weight/height, full name from first/last name, age category from age).

---

## 15. Nested Models

Pydantic models can be used as field types inside other models, creating a **nested / hierarchical structure**.

```python
from pydantic import BaseModel

class Address(BaseModel):
    city: str
    state: str
    pincode: str

class Patient(BaseModel):
    name: str
    age: int
    address: Address   # nested model as a field type
```

### Creating nested model instances
```python
address = Address(city="Guwahati", state="Assam", pincode="781022")
patient = Patient(name="John", age=40, address=address)

# Access nested fields with dot notation
print(patient.address.city)    # "Guwahati"
print(patient.address.state)   # "Assam"
```

### Pydantic also accepts a plain dict for nested models
```python
patient = Patient(name="John", age=40, address={"city": "Guwahati", "state": "Assam", "pincode": "781022"})
# Pydantic auto-converts the dict to an Address instance
```

### Why use nested models?
- Keeps schemas **organized and reusable** — define `Address` once, use in `Patient`, `Doctor`, etc.
- Pydantic validates nested models **recursively** — all inner fields are validated too.
- Generates clean, hierarchical JSON output.

---

## 16. Serialization (`model_dump` & `model_dump_json`)

Serialization is converting a Pydantic model instance back into a plain Python dict or JSON string.

### `model_dump()` — to Python dict
```python
patient.model_dump()
# Returns: {'name': 'John', 'age': 40, 'address': {'city': 'Guwahati', ...}}
# type: dict
```

### `model_dump_json()` — to JSON string
```python
patient.model_dump_json()
# Returns: '{"name":"John","age":40,"address":{"city":"Guwahati",...}}'
# type: str
```

### Useful options

**Exclude fields:**
```python
patient.model_dump(exclude=['address'])
# Returns dict without the 'address' key
```

**Include only specific fields:**
```python
patient.model_dump(include=['name', 'age'])
```

**Exclude fields with `None` value:**
```python
patient.model_dump(exclude_none=True)
```

**Exclude fields with default value:**
```python
patient.model_dump(exclude_defaults=True)
```

### `model_dump` vs `model_dump_json`
| | `model_dump()` | `model_dump_json()` |
|---|---|---|
| Output type | `dict` | `str` (JSON) |
| Use case | Further processing in Python | Sending over HTTP, saving to file |
| Nested models | Converted to nested dicts | Converted to nested JSON objects |
| Computed fields | Included by default | Included by default |

### When is serialization used?
- Returning data from a FastAPI endpoint (FastAPI calls `model_dump` internally).
- Storing model data in a database or file.
- Sending data to another service as JSON.
- Logging or debugging model state.

---

## 17. Project — Insurance Premium Prediction API

A production-style FastAPI application that wraps a trained scikit-learn ML model and predicts an insurance premium category (`Low`, `Medium`, `High`) from user inputs.

### Project structure
```
insurance-premium-prediction/
├── app.py                        # FastAPI app, routes
├── schema/
│   ├── user_input.py             # Pydantic input schema + feature engineering
│   └── prediction_response.py   # Pydantic response schema
├── models/
│   ├── model.pkl                 # Trained sklearn pipeline (pickled)
│   └── predict.py                # Model loading + prediction logic
├── config/
│   └── city_tier.py              # City tier lookup lists
└── requirements.txt
```

---

### Concept: Separating concerns into modules

Instead of putting everything in one file (`app.py`), the project is split:
- **Schema** — input/output validation (Pydantic models).
- **Models** — ML model loading and prediction logic.
- **Config** — static configuration data (city tier lists).
- **App** — only routes and wiring.

This keeps each file small, focused, and easy to test independently.

---

### Concept: Feature engineering inside the Pydantic schema

Raw inputs (`weight`, `height`, `age`, `city`, `smoker`) are not what the ML model was trained on. The model expects derived features: `bmi`, `age_group`, `lifestyle_risk`, `city_tier`.

Instead of computing these in the route or a separate function, they are defined as **`@computed_field` properties directly in the `UserInput` schema**:

```python
class UserInput(BaseModel):
    age: int
    weight: float
    height: float
    smoker: bool
    city: str

    @computed_field
    @property
    def bmi(self) -> float:
        return self.weight / (self.height ** 2)

    @computed_field
    @property
    def age_group(self) -> str:
        if self.age < 25: return "young"
        elif self.age < 45: return "adult"
        elif self.age < 60: return "middle_aged"
        else: return "senior"

    @computed_field
    @property
    def lifestyle_risk(self) -> str:
        if self.smoker and self.bmi > 30: return "high"
        elif self.smoker or self.bmi > 27: return "medium"
        else: return "low"

    @computed_field
    @property
    def city_tier(self) -> int:
        if self.city in tier_1_cities: return 1
        elif self.city in tier_2_cities: return 2
        else: return 3
```

**Why this is good:**
- Feature engineering happens automatically the moment input is validated.
- The route function just reads `data.bmi`, `data.age_group`, etc. — clean and readable.
- If input is invalid, validation fails before any feature computation runs.

---

### Concept: `Literal` for fixed-choice fields

`Literal` from `typing` restricts a field to a fixed set of allowed string values:

```python
from typing import Literal

occupation: Literal['student', 'unemployed', 'private_job', 'government_job', 'business_owner', 'freelancer', 'retired']
```

- If the user sends any other value, Pydantic raises a `422 Unprocessable Entity` automatically.
- Much cleaner than writing a `@field_validator` that checks against a list.
- FastAPI also shows the allowed values in auto-generated docs (`/docs`).

---

### Concept: Input normalization with `@field_validator`

The `city` field uses a `@field_validator` to clean raw input before it is used:

```python
@field_validator('city')
@classmethod
def normalize_city(cls, value):
    value = value.strip()      # remove leading/trailing whitespace
    value = value.title()      # capitalize first letter of each word
    return value
```

Without this, `"guwahati"`, `" Guwahati "`, and `"GUWAHATI"` would all fail the city tier lookup since the lists use title-case names.

---

### Concept: Response model (`response_model`)

The `/predict` route declares a `response_model`:

```python
@app.post('/predict', response_model=PredictionResponse)
def predict_premium(data: UserInput):
    ...
```

`PredictionResponse` is a separate Pydantic model defining what the response looks like:

```python
class PredictionResponse(BaseModel):
    predicted_category: str
    confidence: float
    class_probs: dict[str, float]
```

**Benefits of `response_model`:**
- FastAPI validates and **serializes the output** automatically.
- FastAPI shows the response schema in auto docs (`/docs`).
- Prevents accidentally leaking extra fields in the response.
- Acts as a contract: the API consumer knows exactly what shape to expect.

---

### Concept: Health check endpoint

```python
MODEL_VERSION = "1.0.0"

@app.get('/health')
def health_check():
    return JSONResponse(content={"message": "API is running", "model_version": MODEL_VERSION}, status_code=200)
```

A `/health` endpoint is a production best practice:
- Used by load balancers and container orchestrators (Docker, Kubernetes) to check if the service is alive.
- Returns model version so you can confirm which model version is running without checking logs.

---

### Concept: Model versioning

```python
# models/predict.py
MODEL_VERSION = "1.0.0"
```

Declaring a version constant and exposing it via `/health` lets you:
- Know exactly which model version is serving predictions.
- Detect stale deployments (if the version doesn't match what you expect).

---

### Concept: sklearn pickle version pinning

`model.pkl` was trained with scikit-learn **1.6.1**. Pickle embeds references to internal sklearn class names (e.g. `_RemainderColsList`). If you load the pickle with a **different** sklearn version, you get:

```
AttributeError: Can't get attribute '_RemainderColsList'
```

**Fix:** always use the same sklearn version for training and serving. Pin it in `requirements.txt`:
```
scikit-learn==1.6.1
```

**Long-term:** retrain and re-save `model.pkl` when you upgrade sklearn. Pickle is not guaranteed to be portable across sklearn versions.

---

### Concept: `predict_proba` — confidence and class probabilities

```python
output = model.predict(input_df)[0]                     # predicted class label
confidence = model.predict_proba(input_df)[0].max()     # probability of the top class
class_probs = dict(zip(class_labels, model.predict_proba(input_df)[0]))  # all class probs
```

- `model.predict()` returns the **most likely class** (`"Low"`, `"Medium"`, `"High"`).
- `model.predict_proba()` returns the **probability for each class** as an array.
- `.max()` gives the **confidence** — how sure the model is about its prediction.
- `zip(class_labels, probs)` turns the array into a readable `{"Low": 0.8, "Medium": 0.15, "High": 0.05}` dict.

Returning confidence and class probabilities alongside the prediction makes the API more useful — callers can decide how to act based on certainty.

---

### API endpoints summary

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/` | Welcome message |
| `GET` | `/health` | Health check + model version |
| `POST` | `/predict` | Predict insurance premium category |
