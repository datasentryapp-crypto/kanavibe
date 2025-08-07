from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import auth, material, student, decks, question, quiz, answers, user_progress
from app.core.database import init_pgvector_extension, engine

def create_app() -> FastAPI:
    app = FastAPI(
        title="Kana AI Service",
        version="1.0.0"
    )

    # Optional: CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Ganti untuk restrict origin
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include Routers
    app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
    app.include_router(material.router, prefix="/api/v1/materials", tags=["Materials"])
    app.include_router(student.router, prefix="/api/v1/student", tags=["Student"])
    app.include_router(decks.router, prefix="/api/v1/decks", tags=["Decks"])
    app.include_router(question.router, prefix="/api/v1/questions", tags=["Questions"])
    app.include_router(quiz.router, prefix="/api/v1/quizzes", tags=["Quizzes"])
    app.include_router(answers.router, prefix="/api/v1/answers", tags=["Answers"])
    app.include_router(user_progress.router, prefix="/api/v1/progress", tags=["User Progress"])

    # On Startup Events
    @app.on_event("startup")
    async def startup_event():
        print("Initializing Kana AI Service...")
        await init_pgvector_extension()
    @app.on_event("shutdown")
    async def shutdown_event():
        print("Closing database connections...")
        await engine.dispose()

    return app

app = create_app()
