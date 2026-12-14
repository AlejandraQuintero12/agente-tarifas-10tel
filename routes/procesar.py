"""routes/procesar.py — Sube un PL, lo procesa y entrega OPEN/CLOSE/RESUMEN."""
import os, shutil
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse
from core.procesar_pl import procesar, SALIDA, ENTRADA

router = APIRouter()

@router.post("/procesar", tags=["Tarifas"], summary="Procesar un PL de proveedor")
async def procesar_pl(pl: UploadFile = File(...), proveedor: str = Form(...), tag: str = Form("")):
    """POST /procesar: recibe el PL subido y el nombre del proveedor, lo procesa y devuelve el
    resumen con los enlaces de descarga (OPEN/CLOSE/RESUMEN).
    """
    os.makedirs(ENTRADA, exist_ok=True)
    destino = os.path.join(ENTRADA, os.path.basename(pl.filename))
    with open(destino, "wb") as f:
        shutil.copyfileobj(pl.file, f)
    res = procesar(destino, proveedor, tag or None)
    if res.get("ok"):
        res["archivos"] = [{"nombre": n, "url": f"/descargar/{n}"} for n in res["archivos"]]
    return res

@router.get("/descargar/{nombre}", tags=["Tarifas"], summary="Descargar un archivo generado")
async def descargar(nombre: str):
    """GET /descargar/{nombre}: entrega un archivo generado desde la carpeta de salida."""
    nombre = os.path.basename(nombre)
    ruta = os.path.join(SALIDA, nombre)
    if not os.path.exists(ruta):
        raise HTTPException(status_code=404, detail="Archivo no encontrado")
    return FileResponse(ruta, filename=nombre)
