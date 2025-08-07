import uuid
import re 
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.decks.repository import deck_repository
from app.domain.materials.repository import MaterialRepository
from app.domain.materials.models import Material
from langchain_google_genai import ChatGoogleGenerativeAI
from app.core.config import settings

class DeckService:
    async def split_material(self, db: AsyncSession, material_id: uuid.UUID, user_id: uuid.UUID) -> dict:
        material = await MaterialRepository().get_material_content_by_id(db, material_id)
        if not material or not material.get("content"):
            raise ValueError("Material not found or has no content.")

        text = material["content"]
        # Use Gemini via Langchain to split text
        llm = ChatGoogleGenerativeAI(
            google_api_key=settings.GEMINI_API_KEY,
            model=settings.EMBEDDING_MODEL2
        )
        
        prompt = (
            "Anda adalah asisten yang bertugas menyederhanakan materi ajar. "
            "Pecah materi berikut ini menjadi daftar kartu pembelajaran. "
            "PASTIKAN total jumlah kartu tidak lebih dari 5 kartu pembelajaran.\n\n"
            "Setiap kartu pembelajaran HARUS mewakili MINIMAL 2 topik utama atau sub-bagian yang berbeda dari materi.\n\n"
            "Hasilkan output HANYA dalam format Markdown berikut untuk setiap kartu. "
            "JANGAN sertakan teks pengantar, penutup, atau penjelasan tambahan di luar format ini. "
            "PASTIKAN hanya dalam 1 kartu pembelajaran tidak ada poin yang sama dengan kartu lainnya.\n\n"
            "Setiap kartu harus dimulai dengan '###'.\n"
            "Untuk memastikan setiap kartu memiliki minimal 2 topik, gunakan format di bawah ini.\n\n"
            "### [JUDUL TOPIK 1] & [JUDUL TOPIK 2]\n"
            "- Poin penting pertama dari topik 1\n"
            "- Poin penting kedua dari topik 1\n"
            "- Poin penting pertama dari topik 2\n"
            "- Poin penting kedua dari topik 2\n\n"
            "Teks Materi:\n"
            "---\n\n"
            f"{text}"
        )

        result = llm.invoke(prompt)
        
        # --- Logika parsing dan filtering ---
        pattern = r"###\s*(.*?)(?=(?:###|$))"
        matches = re.findall(pattern, result.content, re.DOTALL)

        # Mengumpulkan data kartu ke dalam list sementara
        deck_cards_data = []
        for match in matches:
            card_content = f"### {match.strip()}"
            deck_cards_data.append(card_content)

        if deck_cards_data:
            first_card_content_check = deck_cards_data[0].lstrip('### ').strip().lower()
            intro_keywords = [
                "tentu, berikut adalah ringkasan materi", 
                "berikut adalah ringkasan materi", 
                "ringkasan materi", 
                "pengantar", 
                "pendahuluan",
                "berikut adalah kartu-kartu pembelajaran"
            ]
            
            is_introductory = False
            for keyword in intro_keywords:
                if keyword in first_card_content_check[:150]:
                    is_introductory = True
                    break
            
            if is_introductory:
                deck_cards_data = deck_cards_data[1:] # Hapus kartu pertama jika teridentifikasi sebagai pengantar
        
        # --- Batasi jumlah kartu maksimal 5 ---
        deck_cards_data = deck_cards_data[:5]

        # Buat deck terlebih dahulu
        deck = await deck_repository.create_deck(db, material_id, material["title"], user_id)
        
        # Tambahkan semua kartu sekaligus ke database
        deck_cards = await deck_repository.add_cards(db, deck.id, deck_cards_data)
        
        return {
            "id": str(deck.id),
            "material_id": str(deck.material_id),
            "title": deck.title,
            "cards": [
                {
                    "id": str(c.id),
                    "content": c.content,
                    "order": int(c.order)
                }
                for c in deck_cards
            ]
        }
    
    async def get_all_decks(self, db: AsyncSession, user_id: uuid.UUID, skip: int = 0, limit: int = 10) -> list[dict]:
        decks = await deck_repository.get_all_decks(db, user_id, skip=skip, limit=limit)
        return [
            {
                "id": str(deck.id),
                "material_id": str(deck.material_id),
                "title": deck.title,
                "created_by": deck.created_by,
                "created_at": deck.created_at.isoformat(),
            }
            for deck in decks
        ]
    
    async def get_deck_with_cards(self, db: AsyncSession, deck_id: uuid.UUID, skip: int = 0, limit: int = 10) -> dict | None:
        result = await deck_repository.get_deck_with_cards(db, deck_id, skip=skip, limit=limit)
        if not result:
            return None
        deck, cards = result
        return {
            "id": str(deck.id),
            "material_id": str(deck.material_id),
            "title": deck.title,
            "cards": [
                {
                    "id": str(card.id),
                    "content": card.content,
                    "order": int(card.order) if card.order is not None else None
                }
                for card in cards
            ],
            "pagination": {
                "skip": skip,
                "limit": limit,
                "count": len(cards)
            }
        }


deck_service = DeckService()