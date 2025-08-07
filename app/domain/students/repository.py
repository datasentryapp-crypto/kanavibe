from datetime import datetime
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import update, select, func
import numpy as np
from app.domain.students.models import Student
from app.domain.students.schemas import CreateStudent

class StudentRepository:
    async def create_student(self, db: AsyncSession, student: CreateStudent) -> Student | None:
        # Convert face_embbeding to numpy array if it's not None
        face_embbeding = list(student.face_embbeding) if student.face_embbeding is not None else None
        new_student = Student(
            full_name=student.full_name,
            face_embbeding=face_embbeding,
            created_by=str(student.user_id),
        )
        db.add(new_student)
        await db.commit()
        await db.refresh(new_student)
        return new_student
    
    async def get_student_by_id(self, db: AsyncSession, student_id: uuid.UUID, user_id: uuid.UUID) -> Student | None:
        query = select(Student).where(Student.id == student_id, Student.is_deleted == False, Student.created_by == user_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()
    
    async def get_all_students(self, db: AsyncSession, user_id: uuid.UUID, skip: int = 0, limit: int = 10) -> list[Student]:
        query = select(Student).where(Student.is_deleted == False, Student.created_by == user_id).offset(skip).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()

    async def kick_student(self, db: AsyncSession, student_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        query = update(Student).where(Student.id == student_id, Student.created_by == user_id).values(is_deleted=True, updated_at=datetime.utcnow(), updated_by=str(user_id))
        result = await db.execute(query)
        await db.commit()
        return result.rowcount > 0
    
    async def find_student_by_embedding(self, db: AsyncSession, embedding: np.ndarray, threshold: float = 0.6) -> Student | None:
        # Ensure embedding is a numpy array of dtype float32
        embedding_np = np.array(embedding, dtype=np.float32)
        # Fetch all students with embeddings
        query = select(Student).where(Student.is_deleted == False, Student.face_embbeding != None)
        result = await db.execute(query)
        students = result.scalars().all()
        min_distance = float('inf')
        matched_student = None
        for student in students:
            student_embedding = np.array(student.face_embbeding, dtype=np.float32)
            # Compute cosine distance
            if student_embedding.shape == embedding_np.shape:
                cosine_sim = np.dot(student_embedding, embedding_np) / (np.linalg.norm(student_embedding) * np.linalg.norm(embedding_np))
                cosine_distance = 1 - cosine_sim
                if cosine_distance < min_distance and cosine_distance < threshold:
                    min_distance = cosine_distance
                    matched_student = student
        return matched_student

student_repository = StudentRepository()