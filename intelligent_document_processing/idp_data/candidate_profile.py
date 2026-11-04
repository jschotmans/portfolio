
from typing import Optional
from pydantic import BaseModel, Field

# ==========================================
# 1. DEFINE THE EXTRACTED SCHEMA (PYDANTIC)
# ==========================================
class CandidateProfile(BaseModel):
    first_name: Optional[str] = Field(
        default=None,
        description="First / given name of the candidate. None if not found."
    )
    middle_name: Optional[str] = Field(
        default=None,
        description="Middle name of the candidate. None if not found."
    )
    last_name: Optional[str] = Field(
        default=None,
        description="Last / family name of the candidate. None if not found."
    )
    date_of_birth: Optional[str] = Field(
        default=None,
        description="Date of birth in DD-MM-YYYY , DD/MM/YYYY or Day Month Year format. None if not found."
    )
    address: Optional[str] = Field(
        default=None,
        description="Street name and house/apartment number. None if not found."
    )
    postal_code: Optional[str] = Field(
        default=None,
        description="Postal / zip code. None if not found."
    )
    city: Optional[str] = Field(
        default=None,
        description="City or municipality. None if not found."
    )
    country: Optional[str] = Field(
        default=None,
        description="Country of residence. None if not found."
    )
    nationality: Optional[str] = Field(
        default=None,
        description="Nationality or citizenship. None if not found."
    )
    phone_number: Optional[str] = Field(
        default=None,
        description="Telephone or mobile phone number. None if not found."
    )
    email: Optional[str] = Field(
        default=None,
        description="Email address. None if not found."
    )
    has_driving_licence: Optional[str] = Field(
        default=None,
        description="Driving licence details (e.g., 'yes'). None if not found."
    )
    type_driving_licence: Optional[str] = Field(
        default=None,
        description="Driving licence categorie (e.g., 'B'). None if not found."
    )
    has_car: Optional[str] = Field(
        default=None,
        description="Is owner of a private car or vehicle. If found, return 'yes', None if not found."
    )


if __name__ == '__main__':

    empty_profile = CandidateProfile()
    print("Empty Profile:", empty_profile.model_dump())

    sample = CandidateProfile(
        first_name="Jane", 
        last_name="Doe", 
        email="jane.doe@example.com",
        has_car="yes"
    )
    print("\nSample Profile:", sample.model_dump())