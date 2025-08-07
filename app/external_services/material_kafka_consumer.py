import asyncio
import json
import uuid
import aiohttp
import tempfile
import PyPDF2
from aiokafka import AIOKafkaConsumer
from aiokafka.admin import AIOKafkaAdminClient, NewTopic
from app.core.config import settings
from app.core.database import async_session
from app.domain.materials.repository import material_repository
from app.domain.decks.services import deck_service
from langchain_google_genai.embeddings import GoogleGenerativeAIEmbeddings

async def process_material_event(event):
    material_id = event["material_id"]
    file_url = event["file_url"]
    # 1. Download PDF
    async with aiohttp.ClientSession() as session:
        async with session.get(file_url) as resp:
            if resp.status != 200:
                print(f"Failed to download PDF: {file_url}")
                return
            pdf_bytes = await resp.read()
    # 2. Extract text
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
        tmp_file.write(pdf_bytes)
        tmp_file.flush()
        reader = PyPDF2.PdfReader(tmp_file.name)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
    # 3. Generate embedding
    embeddings = GoogleGenerativeAIEmbeddings(
        google_api_key=settings.GEMINI_API_KEY,
        model=settings.EMBEDDING_MODEL
    )
    embedding_vector = embeddings.embed_documents([text])[0]
    # 4. Store in DB
    async with async_session() as db:
        await material_repository.save_material_text_and_embedding(
            db, material_id, text, embedding_vector
        )
    print(f"Processed material {material_id}")

async def process_deck_split_event(event):
    material_id = event["material_id"]
    user_id = event["user_id"]
    async with async_session() as db:
        try:
            await deck_service.split_material(db, uuid.UUID(material_id), user_id=user_id)
            print(f"Deck split processed for material {material_id}")
        except Exception as e:
            print(f"Error processing deck split for material {material_id}: {e}")

async def ensure_topic():
    admin = AIOKafkaAdminClient(bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS)
    await admin.start()
    try:
        topics = await admin.list_topics()
        if settings.KAFKA_TOPIC_MATERIAL_UPLOADED not in topics:
            topic = NewTopic(
                name=settings.KAFKA_TOPIC_MATERIAL_UPLOADED,
                num_partitions=1,
                replication_factor=1,
            )
            await admin.create_topics([topic])
            print(f"Created topic: {settings.KAFKA_TOPIC_MATERIAL_UPLOADED}")
    finally:
        await admin.close()

async def ensure_deck_split_topic():
    admin = AIOKafkaAdminClient(bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS)
    await admin.start()
    try:
        topics = await admin.list_topics()
        if "deck_split_material" not in topics:
            topic = NewTopic(
                name="deck_split_material",
                num_partitions=1,
                replication_factor=1,
            )
            await admin.create_topics([topic])
            print(f"Created topic: deck_split_material")
    finally:
        await admin.close()

async def consume():
    await ensure_topic()
    consumer = AIOKafkaConsumer(
        settings.KAFKA_TOPIC_MATERIAL_UPLOADED,
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
        group_id="material_processor"
    )
    await consumer.start()
    try:
        async for msg in consumer:
            event = json.loads(msg.value.decode("utf-8"))
            await process_material_event(event)
    finally:
        await consumer.stop()

async def consume_deck_split():
    await ensure_deck_split_topic()
    consumer = AIOKafkaConsumer(
        "deck_split_material",
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
        group_id="deck_split_processor"
    )
    await consumer.start()
    try:
        async for msg in consumer:
            event = json.loads(msg.value.decode("utf-8"))
            await process_deck_split_event(event)
    finally:
        await consumer.stop()

if __name__ == "__main__":
    async def main():
        await asyncio.gather(
            consume(),
            consume_deck_split()
        )
    asyncio.run(main())
