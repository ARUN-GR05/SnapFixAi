"""Run standalone over stdio: python -m mcp_server.server"""
from datetime import date
from fastmcp import FastMCP
from database.db import SessionLocal
from database.models import Part, Ticket, Warranty

mcp = FastMCP("snapfix")


@mcp.tool
def check_warranty(serial_no: str) -> dict:
    """Look up warranty status by serial number."""
    with SessionLocal() as db:
        w = db.get(Warranty, serial_no.strip().upper())
        if not w:
            return {"found": False}
        return {"found": True, "active": w.expires_on >= date.today(), "expires_on": w.expires_on.isoformat()}


@mcp.tool
def lookup_part_price(error_code: str) -> dict:
    """Find the likely replacement part for an error code."""
    with SessionLocal() as db:
        p = db.query(Part).filter_by(error_code=error_code.strip().upper()).first()
        return {"found": True, "part": p.name, "price_inr": p.price_inr} if p else {"found": False}


@mcp.tool
def create_service_ticket(user_id: int, summary: str, urgency: str) -> dict:
    """Create a ticket. Only the API calls this, after the user confirms."""
    with SessionLocal() as db:
        t = Ticket(user_id=user_id, summary=summary, urgency=urgency)
        db.add(t)
        db.commit()
        return {"ticket_id": t.id}


if __name__ == "__main__":
    mcp.run()
