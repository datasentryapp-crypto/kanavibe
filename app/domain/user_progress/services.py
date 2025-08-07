import uuid
from datetime import datetime
from typing import Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.user_progress.models import UserProgress
from app.domain.user_progress.schemas import CreateUserProgress, UpdateProgressRequest, ProgressAnalytics
from app.domain.user_progress.repository import user_progress_repository
from app.domain.answers.repository import answer_repository
from app.domain.quiz.repository import quiz_repository
from langchain_google_genai import ChatGoogleGenerativeAI
from app.core.config import settings

class UserProgressService:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            google_api_key=settings.GEMINI_API_KEY,
            model=settings.EMBEDDING_MODEL2
        )

    async def get_or_create_progress(self, db: AsyncSession, student_id: uuid.UUID, deck_id: uuid.UUID) -> UserProgress:
        """Get existing progress or create new one"""
        progress = await user_progress_repository.get_progress_by_student_and_deck(db, student_id, deck_id)
        if not progress:
            progress_data = CreateUserProgress(student_id=student_id, deck_id=deck_id)
            progress = await user_progress_repository.create_progress(db, progress_data)
        return progress

    async def update_progress_after_quiz(self, db: AsyncSession, update_request: UpdateProgressRequest, student_id: uuid.UUID) -> UserProgress:
        """Update user progress after completing a quiz"""
        # Get quiz details
        quiz = await quiz_repository.get_quiz_by_id(db, update_request.quiz_id)
        if not quiz:
            raise ValueError("Quiz not found")

        # Get or create progress record
        progress = await self.get_or_create_progress(db, student_id, quiz.deck_card_id)

        # Get all answers for this quiz
        answers = await answer_repository.get_student_answers_for_quiz(db, update_request.quiz_id, student_id)

        # Calculate new metrics
        new_total_questions = progress.total_questions_attempted + update_request.total_questions
        new_correct_answers = progress.correct_answers + update_request.correct_answers
        new_accuracy = (new_correct_answers / new_total_questions) * 100 if new_total_questions > 0 else 0

        # Calculate average time per question
        avg_time = None
        if update_request.total_time and update_request.total_questions > 0:
            current_avg_time = update_request.total_time / update_request.total_questions
            if progress.average_time_per_question:
                # Weighted average with previous data
                total_weight = progress.total_questions_attempted + update_request.total_questions
                avg_time = ((progress.average_time_per_question * progress.total_questions_attempted) + 
                           (current_avg_time * update_request.total_questions)) / total_weight
            else:
                avg_time = current_avg_time

        # Analyze performance using LLM
        performance_analysis = await self._analyze_performance_with_llm(
            progress, answers, update_request.correct_answers, update_request.total_questions
        )

        # Update progress
        updates = {
            'total_questions_attempted': new_total_questions,
            'correct_answers': new_correct_answers,
            'accuracy_rate': new_accuracy,
            'average_time_per_question': avg_time,
            'difficulty_performance': performance_analysis.get('difficulty_performance'),
            'topic_mastery': performance_analysis.get('topic_mastery'),
            'learning_velocity': performance_analysis.get('learning_velocity'),
            'recommended_difficulty': performance_analysis.get('recommended_difficulty', 'medium'),
            'mastery_level': performance_analysis.get('mastery_level', 'beginner')
        }

        return await user_progress_repository.update_progress(db, progress.id, **updates)

    async def _analyze_performance_with_llm(self, progress: UserProgress, answers: list, correct_count: int, total_count: int) -> Dict[str, Any]:
        """Use LLM to analyze performance and provide recommendations"""
        
        current_accuracy = (correct_count / total_count) * 100 if total_count > 0 else 0
        overall_accuracy = progress.accuracy_rate if progress.accuracy_rate else 0
        
        # Prepare context for LLM
        context = f"""
        ANALISIS PERFORMA PEMBELAJARAN SISWA
        
        Data Performa Saat Ini:
        - Akurasi quiz ini: {current_accuracy:.1f}%
        - Akurasi keseluruhan: {overall_accuracy:.1f}%
        - Total pertanyaan dijawab: {progress.total_questions_attempted + total_count}
        - Jawaban benar total: {progress.correct_answers + correct_count}
        - Level saat ini: {progress.mastery_level}
        - Kesulitan yang direkomendasikan: {progress.recommended_difficulty}
        
        Jawaban Quiz Terakhir:
        - Benar: {correct_count}/{total_count}
        - Tingkat keberhasilan: {current_accuracy:.1f}%
        """

        prompt = f"""
        Anda adalah sistem AI untuk pembelajaran adaptif. Analisis performa siswa dan berikan rekomendasi.

        {context}

        Berdasarkan data di atas, berikan analisis dalam format JSON berikut:
        {{
            "difficulty_performance": {{
                "easy": [skor 0-1 untuk performa di soal mudah],
                "medium": [skor 0-1 untuk performa di soal sedang], 
                "hard": [skor 0-1 untuk performa di soal sulit]
            }},
            "topic_mastery": {{
                "current_topic": [skor 0-1 untuk penguasaan topik saat ini],
                "improvement_areas": ["area1", "area2"]
            }},
            "learning_velocity": [pertanyaan per menit, estimasi berdasarkan performa],
            "recommended_difficulty": "[easy/medium/hard] berdasarkan performa",
            "mastery_level": "[beginner/intermediate/advanced/expert]",
            "analysis_summary": "Ringkasan analisis performa dalam 1-2 kalimat"
        }}

        PANDUAN PENILAIAN:
        - Akurasi >80%: tingkatkan kesulitan
        - Akurasi 60-80%: pertahankan level
        - Akurasi <60%: turunkan kesulitan
        - Mastery level berdasarkan konsistensi dan akurasi keseluruhan
        """

        try:
            result = await self.llm.ainvoke(prompt)
            # Parse JSON response
            import json
            analysis = json.loads(result.content)
            return analysis
        except Exception as e:
            print(f"Error in LLM analysis: {e}")
            # Fallback to rule-based analysis
            return self._fallback_analysis(current_accuracy, overall_accuracy)

    def _fallback_analysis(self, current_accuracy: float, overall_accuracy: float) -> Dict[str, Any]:
        """Fallback rule-based analysis if LLM fails"""
        
        # Determine recommended difficulty
        if overall_accuracy > 80:
            recommended_difficulty = "hard"
            mastery_level = "advanced"
        elif overall_accuracy > 60:
            recommended_difficulty = "medium"
            mastery_level = "intermediate"
        else:
            recommended_difficulty = "easy"
            mastery_level = "beginner"

        return {
            "difficulty_performance": {
                "easy": min(overall_accuracy / 100 + 0.2, 1.0),
                "medium": overall_accuracy / 100,
                "hard": max(overall_accuracy / 100 - 0.2, 0.0)
            },
            "topic_mastery": {
                "current_topic": overall_accuracy / 100,
                "improvement_areas": ["comprehension", "application"] if overall_accuracy < 70 else []
            },
            "learning_velocity": 1.5,  # Default estimate
            "recommended_difficulty": recommended_difficulty,
            "mastery_level": mastery_level,
            "analysis_summary": f"Performa saat ini {overall_accuracy:.1f}%, direkomendasikan level {recommended_difficulty}"
        }

    async def get_progress_analytics(self, db: AsyncSession, student_id: uuid.UUID, deck_id: uuid.UUID) -> ProgressAnalytics:
        """Get comprehensive analytics for student progress"""
        progress = await user_progress_repository.get_progress_by_student_and_deck(db, student_id, deck_id)
        if not progress:
            raise ValueError("Progress not found")

        # Generate analytics using LLM
        analytics_prompt = f"""
        Buat analisis pembelajaran komprehensif berdasarkan data berikut:
        
        Data Siswa:
        - Total pertanyaan: {progress.total_questions_attempted}
        - Jawaban benar: {progress.correct_answers}
        - Akurasi: {progress.accuracy_rate:.1f}%
        - Waktu rata-rata per soal: {progress.average_time_per_question or 'N/A'} detik
        - Level penguasaan: {progress.mastery_level}
        - Kesulitan direkomendasikan: {progress.recommended_difficulty}
        
        Berikan analisis dalam format JSON:
        {{
            "overall_performance": {{
                "grade": "[A/B/C/D/F]",
                "summary": "ringkasan performa",
                "strengths": ["kekuatan1", "kekuatan2"],
                "weaknesses": ["kelemahan1", "kelemahan2"]
            }},
            "difficulty_breakdown": {{
                "easy": [persentase keberhasilan],
                "medium": [persentase keberhasilan],
                "hard": [persentase keberhasilan]
            }},
            "learning_trends": {{
                "improvement_rate": "meningkat/stabil/menurun",
                "consistency": "konsisten/tidak konsisten",
                "engagement_level": "tinggi/sedang/rendah"
            }},
            "recommendations": {{
                "next_steps": "langkah selanjutnya",
                "focus_areas": "area yang perlu difokuskan",
                "study_strategy": "strategi belajar yang disarankan"
            }}
        }}
        """

        try:
            result = await self.llm.ainvoke(analytics_prompt)
            import json
            analytics_data = json.loads(result.content)
            
            return ProgressAnalytics(
                overall_performance=analytics_data.get("overall_performance", {}),
                difficulty_breakdown=analytics_data.get("difficulty_breakdown", {}),
                learning_trends=analytics_data.get("learning_trends", {}),
                recommendations=analytics_data.get("recommendations", {})
            )
        except Exception as e:
            print(f"Error generating analytics: {e}")
            # Return basic analytics
            return ProgressAnalytics(
                overall_performance={
                    "grade": "B" if progress.accuracy_rate > 70 else "C",
                    "summary": f"Akurasi {progress.accuracy_rate:.1f}%",
                    "strengths": ["Konsisten mengerjakan"],
                    "weaknesses": ["Perlu peningkatan akurasi"] if progress.accuracy_rate < 70 else []
                },
                difficulty_breakdown=progress.difficulty_performance or {},
                learning_trends={
                    "improvement_rate": "stabil",
                    "consistency": "konsisten",
                    "engagement_level": "sedang"
                },
                recommendations={
                    "next_steps": f"Lanjutkan dengan soal level {progress.recommended_difficulty}",
                    "focus_areas": "Pemahaman konsep dasar",
                    "study_strategy": "Latihan rutin dan review materi"
                }
            )

    async def get_student_all_progress(self, db: AsyncSession, student_id: uuid.UUID, skip: int = 0, limit: int = 10) -> list[UserProgress]:
        """Get all progress records for a student"""
        return await user_progress_repository.get_all_progress_for_student(db, student_id, skip, limit)

user_progress_service = UserProgressService()