from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from .db import SessionLocal, engine, Base
from .schemas import MascotaOut, MascotaCreate, MascotaUpdate
from . import crud

app = FastAPI(title="Mascotas API (FastAPI + MySQL XAMPP)")

async def get_db() -> AsyncSession:
    async with SessionLocal() as session:
        yield session

@app.on_event("startup")
async def on_startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.get("/health")
async def health(db: AsyncSession = Depends(get_db)):
    await db.execute(text("SELECT 1"))
    return {"status": "ok"}

@app.get("/api/mascotas", response_model=list[MascotaOut])
async def get_all(db: AsyncSession = Depends(get_db)):
    mascotas = await crud.listar_mascotas(db)
    return [MascotaOut(id=m.id, nombre=m.nombre, especie=m.especie, edad=m.edad) for m in mascotas]

@app.get("/api/mascotas/{mascota_id}", response_model=MascotaOut)
async def get_one(mascota_id: int, db: AsyncSession = Depends(get_db)):
    m = await crud.obtener_mascota(db, mascota_id)
    if not m:
        raise HTTPException(status_code=404, detail="Mascota no encontrada")
    return MascotaOut(id=m.id, nombre=m.nombre, especie=m.especie, edad=m.edad)

@app.post("/api/mascotas", response_model=MascotaOut, status_code=status.HTTP_201_CREATED)
async def create(payload: MascotaCreate, db: AsyncSession = Depends(get_db)):
    try:
        m = await crud.crear_mascota(db, payload)
        return MascotaOut(id=m.id, nombre=m.nombre, especie=m.especie, edad=m.edad)
    except SQLAlchemyError as e:
        # Mensaje más claro en el log del servidor
        print("ERROR INSERT:", repr(e))
        raise HTTPException(status_code=500, detail="Error al crear mascota")

@app.put("/api/mascotas/{mascota_id}", response_model=MascotaOut)
async def update(mascota_id: int, payload: MascotaUpdate, db: AsyncSession = Depends(get_db)):
    m = await crud.actualizar_mascota(db, mascota_id, payload)
    if not m:
        raise HTTPException(status_code=404, detail="Mascota no encontrada")
    return MascotaOut(id=m.id, nombre=m.nombre, especie=m.especie, edad=m.edad)

@app.delete("/api/mascotas/{mascota_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete(mascota_id: int, db: AsyncSession = Depends(get_db)):
    ok = await crud.eliminar_mascota(db, mascota_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Mascota no encontrada")
    return None


