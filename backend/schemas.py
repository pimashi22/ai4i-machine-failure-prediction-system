from typing import Literal

from pydantic import BaseModel, Field, field_validator


class MachineInput(BaseModel):
    type: Literal["L", "M", "H"] = Field(..., description="Product quality variant")
    air_temp: float = Field(..., ge=250, le=350, description="Air temperature in Kelvin")
    process_temp: float = Field(..., ge=250, le=350, description="Process temperature in Kelvin")
    rotational_speed: float = Field(..., gt=0, le=10000, description="Rotational speed in rpm")
    torque: float = Field(..., ge=0, le=500, description="Torque in Nm")
    tool_wear: float = Field(..., ge=0, le=1000, description="Tool wear in minutes")


class PredictionResponse(BaseModel):
    failure_probability: float
    risk_level: str
    recommended_action: str


class WorkOrderCreate(BaseModel):
    machine_id: str = Field(..., min_length=1, max_length=80)
    risk_level: Literal["Low", "Medium", "High"]
    failure_probability: float = Field(..., ge=0, le=1)
    recommended_action: str = Field(..., min_length=1, max_length=500)
    assigned_to: str | None = Field(default=None, max_length=120)
    due_date: str | None = Field(default=None, max_length=30)

    @field_validator("machine_id")
    @classmethod
    def machine_id_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Machine ID cannot be blank")
        return value


class WorkOrderUpdate(BaseModel):
    status: Literal["Open", "In progress", "Completed"] | None = None
    assigned_to: str | None = Field(default=None, max_length=120)
    due_date: str | None = Field(default=None, max_length=30)
