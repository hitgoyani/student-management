import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
import psycopg2
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_connection():
    return psycopg2.connect(os.getenv('DATABASE_URL'))


class Student(BaseModel):
    id: int = None
    name: str = None
    course: str = None


@app.get('/')
def home():
    return {'message': 'Student Management API is running'}


#get all students
@app.get('/students')
def get_all_students():
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute('SELECT * FROM STUDENTS')
        rows = cursor.fetchall()
        result = []
        for row in rows:
            result.append({
                'id': row[0],
                'name': row[1],
                'course': row[2]
            })
        return result
    finally:
        cursor.close()
        connection.close()


#get single student
@app.get('/students/{id}')
def get_single_student(id: int):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute('SELECT * FROM STUDENTS WHERE id = %s', (id,))
        row = cursor.fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail='ID not found!')
        return {
            'id': row[0],
            'name': row[1],
            'course': row[2]
        }
    finally:
        cursor.close()
        connection.close()


# Create student record
@app.post('/students')
def create_student_record(student: Student):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute('INSERT INTO STUDENTS VALUES (%s, %s, %s)', (student.id, student.name, student.course))
        connection.commit()
        return {'detail': 'Student Record Successfully Created'}
    except psycopg2.IntegrityError:
        connection.rollback()
        raise HTTPException(status_code=400, detail='ID Already Exist')
    finally:
        cursor.close()
        connection.close()


#update(full) student record
@app.put('/students/{id}')
def update_student_record(id: int, student: Student):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute('UPDATE STUDENTS SET id=%s, name=%s, course=%s WHERE id=%s', (student.id, student.name, student.course, id))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail='Invalid ID')
        connection.commit()
        return {'detail': 'Record Updated Successfully'}
    except psycopg2.IntegrityError:
        connection.rollback()
        raise HTTPException(status_code=400, detail='New ID Already Exists!')
    finally:
        cursor.close()
        connection.close()


#partial update
@app.patch('/students/{id}')
def partial_update(id: int, student: Student):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        current_id = id
        if student.id is not None:
            cursor.execute('UPDATE STUDENTS SET id=%s WHERE id=%s', (student.id, current_id))
            current_id = student.id
        if student.name is not None:
            cursor.execute('UPDATE STUDENTS SET name=%s WHERE id=%s', (student.name, current_id))
        if student.course is not None:
            cursor.execute('UPDATE STUDENTS SET course=%s WHERE id=%s', (student.course, current_id))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=400, detail='Invalid ID')
        connection.commit()
        return {'detail': 'Record Partially Updated'}
    finally:
        cursor.close()
        connection.close()


#delete student record
@app.delete('/students/{id}')
def delete_student_record(id: int):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute('DELETE FROM STUDENTS WHERE id = %s', (id,))
        if cursor.rowcount == 0:
            connection.rollback()
            raise HTTPException(status_code=404, detail='ID not found!')
        connection.commit()
        return {'detail': 'Student deleted successfully'}
    finally:
        cursor.close()
        connection.close()
