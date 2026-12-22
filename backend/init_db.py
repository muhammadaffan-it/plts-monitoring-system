
from backend.database import engine, Base, SessionLocal
from backend.models import Tower, MonitoringData


def init_database():

    # Membuat seluruh tabel
    Base.metadata.create_all(bind=engine)

    print("Tabel database berhasil dibuat!")

    db = SessionLocal()

    try:
        towers = [
            Tower(
                id=1,
                name="Tower 1",
                location="PLTS Simulation"
            ),
            Tower(
                id=2,
                name="Tower 2",
                location="PLTS Simulation"
            ),
            Tower(
                id=3,
                name="Tower 3",
                location="PLTS Simulation"
            )
        ]

        for tower in towers:
            existing = db.get(Tower, tower.id)

            if existing is None:
                db.add(tower)

        db.commit()

        print("Data tiga tower berhasil disiapkan!")

        for tower in db.query(Tower).all():
            print(f"ID: {tower.id} | {tower.name}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    init_database()
