"""routes/cambios.py — Feed de tarifas cambiadas (para el panel lateral del frontend)."""
from fastapi import APIRouter
import core.tarifas_motor as T

router = APIRouter()

@router.get("/cambios", tags=["Tarifas"], summary="Cambios de tarifa recientes (JSON)")
async def cambios(dias: int = 30, limite: int = 60):
    """Devuelve los cambios de tarifa recientes del histórico, en JSON, para el panel de novedades."""
    return {"cambios": T.cambios_json(dias=dias, limite=limite)}
