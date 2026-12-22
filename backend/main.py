
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Tower, MonitoringData
from backend.schemas import (
    MonitoringCreate,
    MonitoringResponse,
    TowerResponse
)


app = FastAPI(
    title="PLTS Monitoring System",
    description=(
        "REST API prototipe monitoring PLTS "
        "tiga tower PLTS Simulation "
        "menggunakan data simulasi."
    ),
    version="1.0.0"
)


# Halaman utama API
@app.get("/")
def root():
    return {
        "message": "PLTS Monitoring API is running",
        "project": "PLTS Simulation",
        "mode": "Simulation"
    }


# Mengambil daftar tower
@app.get(
    "/api/towers",
    response_model=list[TowerResponse]
)
def get_towers(db: Session = Depends(get_db)):
    return db.query(Tower).order_by(Tower.id).all()


# Menerima data monitoring
@app.post(
    "/api/monitoring",
    response_model=MonitoringResponse,
    status_code=201
)
def create_monitoring(
    data: MonitoringCreate,
    db: Session = Depends(get_db)
):
    tower = db.get(Tower, data.tower_id)

    if tower is None:
        raise HTTPException(
            status_code=404,
            detail="Tower tidak ditemukan"
        )

    record = MonitoringData(
        **data.model_dump()
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return record


# Mengambil riwayat monitoring
@app.get(
    "/api/monitoring",
    response_model=list[MonitoringResponse]
)
def get_monitoring(
    tower_id: int | None = Query(
        default=None, ge=1, le=3
    ),
    limit: int = Query(
        default=100, ge=1, le=1000
    ),
    db: Session = Depends(get_db)
):
    query = db.query(MonitoringData)

    if tower_id is not None:
        query = query.filter(
            MonitoringData.tower_id == tower_id
        )

    return query.order_by(
        MonitoringData.timestamp.desc(),
        MonitoringData.id.desc()
    ).limit(limit).all()


# Mengambil data terbaru setiap tower
@app.get(
    "/api/monitoring/latest",
    response_model=list[MonitoringResponse]
)
def get_latest_monitoring(
    db: Session = Depends(get_db)
):
    latest_data = []

    towers = db.query(Tower).order_by(Tower.id).all()

    for tower in towers:
        record = (
            db.query(MonitoringData)
            .filter(
                MonitoringData.tower_id == tower.id
            )
            .order_by(
                MonitoringData.timestamp.desc(),
                MonitoringData.id.desc()
            )
            .first()
        )

        if record is not None:
            latest_data.append(record)

    return latest_data
