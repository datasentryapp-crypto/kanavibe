import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import require_role, verify_token
from app.domain.users.schemas import UserRole
from app.utils.response_util import create_response
from app.domain.decks.services import deck_service
from app.utils.kafka_util import get_kafka_producer  # add import
import json  # add import

router = APIRouter()

@router.post("/split/{material_id}")
async def split_material(
    material_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    payload: dict = Depends(verify_token),
    user: dict = Depends(require_role(UserRole.TEACHER)),
    kafka_producer = Depends(get_kafka_producer)  # add kafka producer dependency
):
    try:
        user_id = payload.get("user_id")
        # Send event to Kafka for async processing
        event = {
            "material_id": str(material_id),
            "user_id": user_id
        }
        await kafka_producer.send_and_wait(
            "deck_split_material",  # topic name (choose a topic for deck split)
            json.dumps(event).encode("utf-8")
        )
        return create_response(success=True, message="Material split request submitted", data={"material_id": str(material_id)})
    except Exception as e:
        return create_response(success=False, message=str(e), error_code="500", status_code=500)

@router.get("/{deck_id}")
async def get_deck_with_cards(
    deck_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 10,
    payload: dict = Depends(verify_token)
):
    result = await deck_service.get_deck_with_cards(db, deck_id, skip=skip, limit=limit)
    
    if not result:
        return create_response(
            success=False,
            message="Deck not found",
            error_code="404",
            status_code=404
        )
    
    return create_response(
        success=True,
        message="Deck fetched successfully",
        data={
            "deck": {
                "id": result["id"],
                "title": result["title"],
                "material_id": result["material_id"]
            },
            "cards": result["cards"],
        },
        pagination=result["pagination"],
        status_code=200
    )

@router.get("/")
async def get_all_decks_created(
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 10,
    payload: dict = Depends(verify_token)
):
    user_id = payload.get("created_by")
    decks = await deck_service.get_all_decks(db, user_id, skip=skip, limit=limit)
    return create_response(success=True, message="Decks fetched successfully", data=decks)