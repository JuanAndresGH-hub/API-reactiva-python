from typing import Sequence
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from .models import Mascota
from .schemas import MascotaCreate, MascotaUpdate

async def listar_mascotas(db: AsyncSession) -> Sequence[Mascota]:
    res = await db.execute(select(Mascota).order_by(Mascota.id))
    return res.scalars().all()

async def obtener_mascota(db: AsyncSession, mascota_id: int) -> Mascota | None:
    res = await db.execute(select(Mascota).where(Mascota.id == mascota_id))
    return res.scalar_one_or_none()

async def crear_mascota(db: AsyncSession, data: MascotaCreate) -> Mascota:
    # Pydantic v2:
    mascota = Mascota(**data.model_dump())
    db.add(mascota)
    try:
        await db.commit()
        await db.refresh(mascota)
        return mascota
    except (IntegrityError, SQLAlchemyError):
        await db.rollback()
        raise

async def actualizar_mascota(db: AsyncSession, mascota_id: int, data: MascotaUpdate) -> Mascota | None:
    values = {k: v for k, v in data.model_dump(exclude_unset=True).items()}
    if not values:
        return await obtener_mascota(db, mascota_id)
    await db.execute(update(Mascota).where(Mascota.id == mascota_id).values(**values))
    await db.commit()
    return await obtener_mascota(db, mascota_id)

async def eliminar_mascota(db: AsyncSession, mascota_id: int) -> bool:
    res = await db.execute(delete(Mascota).where(Mascota.id == mascota_id))
    await db.commit()
    return res.rowcount > 0
