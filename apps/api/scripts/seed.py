from app.db.session import SessionLocal
from app.services.bootstrap import bootstrap_defaults


if __name__ == "__main__":
    db = SessionLocal()
    try:
        bootstrap_defaults(db)
        db.commit()
        print("Bootstrap concluído")
    finally:
        db.close()
