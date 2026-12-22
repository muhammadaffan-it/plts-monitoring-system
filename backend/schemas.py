
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


# Format data yang diterima API
class MonitoringCreate(BaseModel):
    tower_id: int = Field(ge=1, le=3)
    battery_voltage: float = Field(ge=0)
    pv_voltage: float = Field(ge=0)
    charging_current: float = Field(ge=0)
    charging_power: float = Field(ge=0)
    status: str = Field(min_length=1, max_length=50)


# Format data yang dikembalikan API
class MonitoringResponse(MonitoringCreate):
    id: int
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)


# Format informasi tower
class TowerResponse(BaseModel):
    id: int
    name: str
    location: str

    model_config = ConfigDict(from_attributes=True)
