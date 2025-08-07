import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.students.models import Student
from app.domain.students.schemas import CreateStudent
from app.domain.students.repository import student_repository
from app.domain.students.face_recognition import face_recognition_service
from app.domain.students.schemas import LoginStudentRequest, StudentLoginResponse
import numpy as np

class StudentService:
    async def create_student(self, db: AsyncSession, student_data: CreateStudent) -> Student | None:
        student = await student_repository.create_student(db, student_data)
        return student
    
    async def get_student_by_id(self, db: AsyncSession, student_id: uuid.UUID, user_id: uuid.UUID) -> Student | None:
        student = await student_repository.get_student_by_id(db, student_id, user_id)
        return student
    
    async def get_all_students(self, db: AsyncSession, user_id: uuid.UUID, skip: int = 0, limit: int = 10) -> list[Student]:
        students = await student_repository.get_all_students(db, user_id, skip=skip, limit=limit)
        return students
    
    async def kick_student(self, db: AsyncSession, student_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        result = await student_repository.kick_student(db, student_id, user_id)
        return result
    
    async def login_student(self, db: AsyncSession, photo_bytes: bytes) -> Student | None:
        embedding = face_recognition_service.extract_embedding(photo_bytes)
        student = await student_repository.find_student_by_embedding(db, np.array(embedding, dtype=np.float32))
        return student

student_service = StudentService()