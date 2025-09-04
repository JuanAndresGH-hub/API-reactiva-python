from pydantic import BaseModel, Field

class MascotaBase(BaseModel):
    nombre: str = Field(..., max_length=100)
    especie: str = Field(..., max_length=50)
    edad: int = Field(ge=0)

class MascotaCreate(MascotaBase):
    pass

class MascotaUpdate(BaseModel):
    nombre: str | None = Field(None, max_length=100)
    especie: str | None = Field(None, max_length=50)
    edad: int | None = Field(default=None, ge=0)

class MascotaOut(MascotaBase):
    id: int
