
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    ForeignKey,
    func
)
from sqlalchemy.orm import relationship
from backend.database import Base


# Tabel identitas tower
class Tower(Base):
    __tablename__ = "towers"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    location = Column(String(150), nullable=False)

    monitoring_records = relationship(
        "MonitoringData",
        back_populates="tower"
    )


# Tabel data monitoring PLTS
class MonitoringData(Base):
    __tablename__ = "monitoring_data"

    id = Column(Integer, primary_key=True, autoincrement=True)

    tower_id = Column(
        Integer,
        ForeignKey("towers.id"),
        nullable=False,
        index=True
    )

    battery_voltage = Column(Float, nullable=False)
    pv_voltage = Column(Float, nullable=False)
    charging_current = Column(Float, nullable=False)
    charging_power = Column(Float, nullable=False)
    status = Column(String(50), nullable=False)

    timestamp = Column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )

    tower = relationship(
        "Tower",
        back_populates="monitoring_records"
    )
