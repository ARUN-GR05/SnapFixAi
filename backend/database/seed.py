"""Parts and error codes from the Electrolux ENV06/EWM2100 manual (fictional INR prices & serials).
Run: python -m database.seed"""
from datetime import date, timedelta
from sqlalchemy import text
from database.db import Base, SessionLocal, engine
from database.models import Part, Warranty

_TABLES = ("users", "warranties", "parts", "tickets")


def _enable_postgres_rls() -> None:
    """Enable RLS on Supabase public tables so anon/authenticated Data API keys cannot read them."""
    if engine.dialect.name != "postgresql":
        return
    with engine.begin() as conn:
        for table in _TABLES:
            conn.execute(text(f"ALTER TABLE public.{table} ENABLE ROW LEVEL SECURITY"))


def seed() -> None:
    Base.metadata.create_all(engine)
    _enable_postgres_rls()
    with SessionLocal() as db:
        if db.query(Part).first():
            return
        db.add_all([
            Part(error_code="E11", name="Water fill solenoid valve", price_inr=850),
            Part(error_code="E21", name="Drain pump", price_inr=1450),
            Part(error_code="E31", name="Analogue pressure switch", price_inr=950),
            Part(error_code="E41", name="Door safety interlock", price_inr=1100),
            Part(error_code="E52", name="Motor tachometric generator", price_inr=1600),
            Part(error_code="E69", name="Washing heating element", price_inr=1350),
            Part(error_code="E71", name="NTC temperature sensor", price_inr=650),
            Warranty(serial_no="WM-1001", model="Electrolux EWM2100 WM", expires_on=date.today() + timedelta(days=300)),
            Warranty(serial_no="WM-2002", model="Electrolux EWM2100 WD", expires_on=date.today() - timedelta(days=90)),
        ])
        db.commit()


if __name__ == "__main__":
    seed()
