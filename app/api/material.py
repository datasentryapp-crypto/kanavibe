from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import require_role, verify_token
from app.domain.users.schemas import UserRole
from app.utils.response_util import create_response
from app.utils.upload_file_util import upload_to_supabase
from io import BytesIO
from app.domain.materials.schemas import UploadMaterial, MaterialResponse
from app.domain.materials.services import MaterialService
from aiokafka import AIOKafkaProducer
from app.core.config import settings
from app.utils.kafka_util import get_kafka_producer
import json
import uuid

router = APIRouter()
material_service = MaterialService()

KAFKA_BOOTSTRAP_SERVERS = settings.KAFKA_BOOTSTRAP_SERVERS
KAFKA_TOPIC = settings.KAFKA_TOPIC_MATERIAL_UPLOADED

@router.post("/upload", response_model=MaterialResponse)
async def upload_materi(
    file: UploadFile = File(...),
    title: str = Form(...),
    db: AsyncSession = Depends(get_db),
    payload: dict = Depends(verify_token),
    user: dict = Depends(require_role(UserRole.TEACHER)),
    producer: AIOKafkaProducer = Depends(get_kafka_producer)
):
    # Only allow PDF files
    if not file.filename.lower().endswith('.pdf') or file.content_type != 'application/pdf':
        return create_response(
            success=False,
            message="Only PDF files are allowed.",
            error_code="400",
            status_code=400
        )

    try:
        file_content = await file.read()
        file_name = f"materials/{uuid.uuid4()}_{file.filename}"
        file_url = upload_to_supabase(file_name, file_content)
    except Exception as e:
        return create_response(
            success=False,
            message=f"File upload failed: {str(e)}",
            error_code="500",
            status_code=500
        )

    user_id = payload.get("user_id")
    material_data = UploadMaterial(
        title=title,
        file_url=file_url,
        user_id=uuid.UUID(user_id) if not isinstance(user_id, uuid.UUID) else user_id
    )
    material = await material_service.upload_material(db, material_data)
    if not material:
        return create_response(
            success=False,
            message="Failed to save material to database",
            error_code="500",
            status_code=500
        )

    # Publish event to Kafka
    event = {
        "material_id": str(material.id),
        "file_url": material.file_url,
        "title": material.title,
        "user_id": str(material.created_by)
    }
    await producer.send_and_wait(KAFKA_TOPIC, json.dumps(event).encode("utf-8"))

    return create_response(success=True, message="Material uploaded successfully", data={"id": str(material.id), "title": material.title, "file_url": material.file_url}, status_code=201)

@router.get("/{material_id}", response_model=MaterialResponse)
async def get_material_content(
    material_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    payload: dict = Depends(verify_token)
):
    material = await material_service.get_material_content_by_id(db, material_id)
    if not material:
        return create_response(
            success=False,
            message="Material not found",
            error_code="404",
            status_code=404
        )
    
    return create_response(success=True, message="Material content fetched successfully", data=material, status_code=200)

@router.get("/", response_model=list[MaterialResponse])
async def get_all_materials(
    db: AsyncSession = Depends(get_db),
    payload: dict = Depends(verify_token),
    skip: int = 0,
    limit: int = 10
):
    user_id = uuid.UUID(payload.get("user_id")) if not isinstance(payload.get("user_id"), uuid.UUID) else payload.get("user_id")
    materials = await material_service.get_all_materials(db, user_id, skip=skip, limit=limit)
    
    return create_response(success=True, message="Materials fetched successfully", data=materials, status_code=200)

@router.delete("/{material_id}", response_model=dict)
async def delete_material(
    material_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    payload: dict = Depends(verify_token),
    user: dict = Depends(require_role(UserRole.TEACHER))
):
    user_id = payload.get("user_id")
    await material_service.delete_material_by_id(db, material_id, uuid.UUID(user_id))
    return create_response(success=True, message="Material deleted successfully", status_code=202)