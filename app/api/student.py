import uuid
import logging
from fastapi import APIRouter, Depends, Query, UploadFile, File, HTTPException, Form
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import require_role, verify_token
from app.core.security import create_access_token
from app.domain.users.schemas import UserRole
from app.utils.response_util import create_response
from app.domain.students.schemas import CreateStudent, StudentResponse
from app.domain.students.services import StudentService
from app.domain.students.face_recognition import face_recognition_service

router = APIRouter()
student_service = StudentService()

@router.post("/create")
async def create_student(
    name: str = Form(...),
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    payload: dict = Depends(verify_token),
    user: dict = Depends(require_role(UserRole.TEACHER))
):
    try:
        contents = await file.read()
        embedding = face_recognition_service.extract_embedding(contents)
        user_id_payload = payload.get("user_id")
        user_id = uuid.UUID(user_id_payload) if not isinstance(user_id_payload, uuid.UUID) else user_id_payload
        
        student_data = CreateStudent(
            full_name=name,
            face_embbeding=embedding,
            user_id=str(user_id)
        )
        student = await student_service.create_student(db, student_data)
        
        if not student:
            create_response(
                success=False,
                message="Failed to create student.",
                error_code="500",
                status_code=500
            )
        student_data_dict = {
            "id": str(student.id),
            "full_name": student.full_name,
            "role": student.role if student.role else None,
        }
        
        return create_response(
            success=True, 
            message="Student added successfully", 
            data=student_data_dict
        )

    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        logging.exception("Internal server error while processing face")
        raise HTTPException(status_code=500, detail="Internal server error while processing face")

@router.get("/{student_id}", response_model=StudentResponse)
async def get_student_by_id(
    student_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    payload: dict = Depends(verify_token),
    user: dict = Depends(require_role(UserRole.TEACHER))
):
    user_id = uuid.UUID(payload.get("user_id")) if not isinstance(payload.get("user_id"), uuid.UUID) else payload.get("user_id")
    student = await student_service.get_student_by_id(db, student_id, user_id)
    if not student:
        return create_response(
            success=False,
            message="Student not found.",
            error_code="404",
            status_code=404
        )
    student_response_dict = {
        "id": str(student.id),
        "full_name": student.full_name,
        "role": student.role if student.role else None,
    }
    return create_response(success=True, message="Detail student fetched successfully", data=student_response_dict)

@router.get("/", response_model=list[StudentResponse])
async def get_all_students(
    db: AsyncSession = Depends(get_db),
    payload: dict = Depends(verify_token),
    user: dict = Depends(require_role(UserRole.TEACHER)),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1)
):
    user_id = uuid.UUID(payload.get("user_id")) if not isinstance(payload.get("user_id"), uuid.UUID) else payload.get("user_id")
    students = await student_service.get_all_students(db, user_id, skip=skip, limit=limit)
    # Convert each student to a dictionary and ensure data types are serializable
    student_responses = [
        {
            "id": str(s.id),
            "full_name": s.full_name,
            "role": s.role if s.role else None,
        }
        for s in students
    ]
    return create_response(success=True, message="All student information fetched successfully", data=student_responses)

@router.delete("/{student_id}")
async def kick_student(
    student_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    payload: dict = Depends(verify_token),
    user: dict = Depends(require_role(UserRole.TEACHER))
):
    user_id = uuid.UUID(payload.get("user_id")) if not isinstance(payload.get("user_id"), uuid.UUID) else payload.get("user_id")
    result = await student_service.kick_student(db, student_id, user_id)
    if not result:
        return create_response(
            success=False,
            message="Failed to kick student or student not found.",
            error_code="404",
            status_code=404
        )
    return create_response(success=True, message="Student kicked successfully")

@router.post("/login", response_model=StudentResponse)
async def login_student(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    try:
        contents = await file.read()
        student = await student_service.login_student(db, contents)
        if not student:
            return create_response(
                success=False,
                message="Student not found or face recognition failed.",
                error_code="404",
                status_code=404
            )
        
        access_token = create_access_token(data={"sub": str(student.id), "role": student.role, "created_by": str(student.created_by)})
        
        student_response_dict = {
            "id": str(student.id),
            "full_name": student.full_name,
            "role": student.role if student.role else None,
            "access_token": access_token
        }
        return create_response(success=True, message="Student logged in successfully", data=student_response_dict)
    
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        logging.exception("Internal server error while processing face")
        raise HTTPException(status_code=500, detail="Internal server error while processing face")