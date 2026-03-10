from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List

app = FastAPI(title="Student Management System")


class StudentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    age: int = Field(ge=16, le=60)
    email: EmailStr
    course: int = Field(ge=1, le=6)

class Student(StudentCreate):
    id: int

class StudentResponse(BaseModel):
    id: int
    name: str
    age: int
    email: EmailStr
    course: int

class StudentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2)
    age: Optional[int] = Field(None, ge=16, le=60)
    email: Optional[EmailStr] = None
    course: Optional [int] = Field(None, ge=1, le=6)

students_db = []
id_counter: int = 1

@app.get("/students/", response_model=List[Student])
def get_all_students(course: Optional[int] = Query(None, ge=1, le=6)):
    if course is None:
        return students_db
    filtered_students = [s for s in students_db if s.course == course]
    return filtered_students

@app.get("/students/{student_id}", response_model=Student)
def get_student(student_id: int):
    for s in students_db:
        if s.id == student_id:
            return s
    raise HTTPException(status_code=404, detail="Студент не найден")

@app.post("/students/", response_model=Student, status_code=201)
def create_student(student_data: StudentCreate):
    global id_counter
    new_student = Student(id=id_counter, **student_data.model_dump())
    students_db.append(new_student)
    id_counter += 1
    return new_student

@app.put("/students/{student_id}", response_model=Student)
def update_student(student_id: int, updated_data: StudentCreate):
    for i, s in enumerate(students_db):
        if s.id == student_id:
            # Создаем обновленный объект, сохраняя старый ID
            new_student = Student(id=student_id, **updated_data.model_dump())
            students_db[i] = new_student
            return new_student
    raise HTTPException(status_code=404, detail="Студент не найден")

@app.patch("/students/{student_id}", response_model=Student)
def update_student(student_id: int, student_data: StudentUpdate):
    student = next((s for s in students_db if s.id == student_id), None)
    if not student:
        raise HTTPException(status_code=404, detail="Студент не найден")
    
    update_data = student_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(student, key, value)
        
    return student

@app.delete("/students/{student_id}", status_code=204)
def delete_student(student_id: int):
    for i, s in enumerate(students_db):
        if s.id == student_id:
            students_db.pop(i)
            return
    raise HTTPException(status_code=404, detail="Студент не найден")