from pydantic import BaseModel, Field
from datetime import date
from typing import Optional

class VehicleInsurancePolicy(BaseModel):
    name: str = Field(..., description="Policy holder name")
    email: str = Field(..., description="User's email address")
    insurer: str = Field(..., description="Insurance company name")
    policy_number: str = Field(..., description="Policy number issued by insurer")
    policy_start_date: date = Field(..., description="Insurance policy start date")
    policy_end_date: date = Field(..., description="Insurance policy end date")
    date_of_policy: date = Field(..., description="Date when policy was issued")
    expiry_date: date = Field(..., description="Date when the policy expires")
    vehicle_type: str = Field(..., description="Type of vehicle: Bike, Scooter, or Car")
    submitted_at: Optional[str] = Field(None, description="Submission time")

class MedicalInsurancePolicy(BaseModel):
    name: str = Field(..., description="Policy holder name")
    email: str = Field(..., description="User's email address")
    insurer: str = Field(..., description="Insurance company name")
    policy_number: str = Field(..., description="Policy number issued by insurer")
    policy_start_date: date = Field(..., description="Start of insurance coverage")
    policy_end_date: date = Field(..., description="End of insurance coverage")
    date_of_policy: date = Field(..., description="Date when policy was issued")
    expiry_date: date = Field(..., description="Date when policy expires")
    submitted_at: Optional[str] = Field(None, description="Submission time")