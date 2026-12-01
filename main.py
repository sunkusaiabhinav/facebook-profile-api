from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, EmailStr, Field
from datetime import date
from typing import Optional
from enum import Enum
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(
    title="Facebook Profile API",
    description="CRUD API using HTTP Methods and Status Codes",
    version="2.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)




# -----------------------------
# 1. Gender Enum
# -----------------------------

class Gender(str, Enum):
    male = "Male"
    female = "Female"
    other = "Other"
    prefer_not_to_say = "Prefer not to say"


# -----------------------------
# 2. Profile Model
# -----------------------------

class Profile(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    avatar: Optional[str] = None
    dob: date
    email: EmailStr
    phone: str = Field(min_length=7, max_length=20)
    country: str
    city: str
    gender: Gender


# -----------------------------
# 3. Partial Update Model
# -----------------------------

class ProfilePatch(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    avatar: Optional[str] = None
    dob: Optional[date] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(default=None, min_length=7, max_length=20)
    country: Optional[str] = None
    city: Optional[str] = None
    gender: Optional[Gender] = None


# -----------------------------
# 4. Temporary Storage
# -----------------------------

profiles = {}
next_id = 1


# -----------------------------
# 5. Age Calculation
# -----------------------------

def calculate_age(dob: date):

    today = date.today()

    age = today.year - dob.year

    if (today.month, today.day) < (dob.month, dob.day):
        age -= 1

    if age < 0 or age > 120:
        raise HTTPException(
            status_code=422,
            detail="Invalid date of birth"
        )

    return age


# -----------------------------
# 6. Home Endpoint
# -----------------------------

@app.get("/")
def home():

    return {
        "message": "Welcome to Facebook Profile API",
        "docs": "/docs"
    }


# -----------------------------
# 7. POST - Create Profile
# -----------------------------

@app.post(
    "/profiles",
    status_code=status.HTTP_201_CREATED
)
def create_profile(profile: Profile):

    global next_id

    age = calculate_age(profile.dob)

    profile_id = next_id
    next_id += 1

    profiles[profile_id] = profile

    return {
        "message": "Profile created successfully",
        "profile_id": profile_id,
        "age": age,
        "profile": profile
    }


# -----------------------------
# 8. GET - Retrieve All Profiles
# -----------------------------

@app.get("/profiles")
def get_all_profiles():

    return {
        "total_profiles": len(profiles),
        "profiles": [
            {
                "id": profile_id,
                "age": calculate_age(profile.dob),
                **profile.model_dump()
            }
            for profile_id, profile in profiles.items()
        ]
    }


# -----------------------------
# 9. GET - Retrieve One Profile
# -----------------------------

@app.get("/profiles/{profile_id}")
def get_profile(profile_id: int):

    profile = profiles.get(profile_id)

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Profile not found"
        )

    return {
        "profile_id": profile_id,
        "age": calculate_age(profile.dob),
        "profile": profile
    }


# -----------------------------
# 10. PUT - Replace Entire Profile
# -----------------------------

@app.put("/profiles/{profile_id}")
def update_profile(profile_id: int, profile: Profile):

    if profile_id not in profiles:
        raise HTTPException(
            status_code=404,
            detail="Profile not found"
        )

    age = calculate_age(profile.dob)

    profiles[profile_id] = profile

    return {
        "message": "Profile completely updated",
        "profile_id": profile_id,
        "age": age,
        "profile": profile
    }


# -----------------------------
# 11. PATCH - Update Selected Fields
# -----------------------------

@app.patch("/profiles/{profile_id}")
def partial_update_profile(
    profile_id: int,
    update_data: ProfilePatch
):

    if profile_id not in profiles:
        raise HTTPException(
            status_code=404,
            detail="Profile not found"
        )

    existing_profile = profiles[profile_id]

    # Convert existing profile into dictionary
    updated_data = existing_profile.model_dump()

    # Get only fields provided by the client
    changes = update_data.model_dump(exclude_unset=True)

    # Apply selected changes
    updated_data.update(changes)

    # Validate the complete updated profile
    updated_profile = Profile.model_validate(updated_data)

    age = calculate_age(updated_profile.dob)

    profiles[profile_id] = updated_profile

    return {
        "message": "Profile partially updated",
        "profile_id": profile_id,
        "age": age,
        "profile": updated_profile
    }


# -----------------------------
# 12. DELETE - Remove Profile
# -----------------------------

@app.delete(
    "/profiles/{profile_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_profile(profile_id: int):

    if profile_id not in profiles:
        raise HTTPException(
            status_code=404,
            detail="Profile not found"
        )

    del profiles[profile_id]

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )


# -----------------------------
# 13. HEAD - Check Profile
# -----------------------------

@app.head("/profiles/{profile_id}")
def check_profile(profile_id: int):

    if profile_id not in profiles:
        raise HTTPException(
            status_code=404,
            detail="Profile not found"
        )

    return Response(status_code=200)


# -----------------------------
# 14. OPTIONS - Check Supported Methods
# -----------------------------

@app.options("/profiles/{profile_id}")
def profile_options():

    return Response(
        status_code=204,
        headers={
            "Allow": "GET, PUT, PATCH, DELETE, HEAD, OPTIONS"
        }
    )


# ---------------------------------
# 5xx - SERVER ERROR EXAMPLES
# ---------------------------------

# 500 - Internal Server Error
@app.get("/test-500")
def test_internal_server_error():

    result = 10 / 0

    return {
        "message": "Success",
        "result": result
    }


# 501 - Not Implemented
@app.get("/test-501")
def test_not_implemented():

    raise HTTPException(
        status_code=501,
        detail="This feature is not implemented yet"
    )


# 503 - Service Unavailable
@app.get("/test-503")
def test_service_unavailable():

    raise HTTPException(
        status_code=503,
        detail="Facebook Profile API is temporarily unavailable"
    )
