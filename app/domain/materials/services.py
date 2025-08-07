import uuid
from jose import JWTError
import jwt
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.materials.models import Material
from app.domain.materials.schemas import UploadMaterial
from app.domain.materials.repository import material_repository

class MaterialService:
    async def upload_material(self, db: AsyncSession, material_data: UploadMaterial) -> Material | None:
        material = await material_repository.upload_material(db, material_data)
        return material
    
    async def get_material_content_by_id(self, db: AsyncSession, material_id: uuid.UUID) -> Material | None:
        material = await material_repository.get_material_content_by_id(db, material_id)
        return material
    
    async def get_all_materials(self, db: AsyncSession, user_id: uuid.UUID, skip: int = 0, limit: int = 10) -> list[dict]:
        materials = await material_repository.get_all_materials(db, user_id, skip=skip, limit=limit)
        return materials

    async def delete_material_by_id(self, db: AsyncSession, material_id: uuid.UUID, user_id: uuid.UUID) -> None:
        await material_repository.delete_material_by_id(db, material_id, user_id)