import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.domain.decks.models import Deck, DeckCard

class DeckRepository:
    async def create_deck(self, db: AsyncSession, material_id: uuid.UUID, title: str, user_id: uuid.UUID) -> Deck:
        deck = Deck(material_id=material_id, title=title, created_by=str(user_id))
        db.add(deck)
        await db.commit()
        await db.refresh(deck)
        return deck

    async def add_cards(self, db: AsyncSession, deck_id: uuid.UUID, cards: list[str]):
        deck_cards = [
            DeckCard(deck_id=deck_id, content=card, order=str(i))
            for i, card in enumerate(cards)
        ]
        db.add_all(deck_cards)
        await db.commit()
        return deck_cards

    async def get_deck_with_cards(self, db: AsyncSession, deck_id: uuid.UUID, skip: int = 0, limit: int = 10):
        deck = await db.get(Deck, deck_id)
        if not deck:
            return None
        query = (select(DeckCard).where(DeckCard.deck_id == deck_id).offset(skip).limit(limit))
        result = await db.execute(query)
        cards = result.scalars().all()
        return deck, cards
    
    async def get_all_decks(self, db: AsyncSession, user_id: uuid.UUID, skip: int = 0, limit: int = 10) -> list[Deck]:
        query = select(Deck).where(Deck.is_deleted == False, Deck.created_by == str(user_id)).offset(skip).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_deck_card_content(self, db: AsyncSession, deck_card_id: uuid.UUID) -> str | None:
        result = await db.execute(
            select(DeckCard.content)
            .where(DeckCard.id == deck_card_id)
        )
        return result.scalar_one_or_none()

deck_repository = DeckRepository()
