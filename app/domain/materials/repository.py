from datetime import datetime
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import update, select
from app.domain.materials.models import Material
from app.domain.materials.schemas import UploadMaterial


class MaterialRepository:
    async def upload_material(self, db: AsyncSession, material: UploadMaterial) -> Material | None :
        new_material = Material(
            title=material.title,
            file_url=material.file_url,
            created_by=str(material.user_id),
        )
        db.add(new_material)
        await db.commit()
        await db.refresh(new_material)
        return new_material
    
    async def save_material_text_and_embedding(self, db: AsyncSession, material_id, text: str, embedding: list[float]):
        await db.execute(
            update(Material)
            .where(Material.id == material_id)
            .values(text_content=text, embedding=embedding)
        )
        await db.commit()

    async def get_material_content_by_id(self, db: AsyncSession, material_id: uuid.UUID) -> Material | None:
        query = select(Material).where(Material.id == material_id)
        result = await db.execute(query)
        material = result.scalar_one_or_none()
        if material and material.is_deleted:
            return None
        return {"id_material": str(material.id), "file_url": material.file_url, "title": material.title, "content": material.text_content} if material else None
    
    async def get_all_materials(self, db: AsyncSession, user_id: uuid.UUID, skip: int = 0, limit: int = 10) -> list[dict]:
        query = select(Material).where(Material.is_deleted == False, Material.created_by == str(user_id)).offset(skip).limit(limit)
        result = await db.execute(query)
        materials = result.scalars().all()
        return [
            {
                "id_material": str(m.id),
                "file_url": m.file_url,
                "title": m.title,
                "content": m.text_content
            }
            for m in materials
        ]

    async def delete_material_by_id(self, db: AsyncSession, material_id: uuid.UUID, user_id: uuid.UUID):
        await db.execute(
            update(Material)
            .where(Material.id == material_id)
            .values(is_deleted=True, deleted_at=datetime.now(), deleted_by=str(user_id))
        )
        await db.commit()

material_repository = MaterialRepository()