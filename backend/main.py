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
    allow_origins=["*"],  # Allows specific origins defined in the list above
    allow_credentials=False,  # Allows cookies, authorization headers, or TLS client certificates
    allow_methods=["*"],  # Allows all HTTP methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Allows all headers (Authorization, Content-Type, etc.)
)


# connection = psycopg2.connect(
#     host = 'localhost',
#     port = '5432',
#     database = 'postgres',
#     user = 'postgres',
#     password = 'hit'
# )

connection = psycopg2.connect(os.getenv('DATABASE_URL'))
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
    cursor = connection.cursor()
    cursor.execute('SELECT * FROM STUDENTS')
    rows = cursor.fetchall()
    print(rows) #{(102, 'elon', 'react'), (103, 'steve', 'ML')}
    result = []
    for row in rows:
        result.append({
            'id' : row[0],
            'name' : row[1],
            'course' : row[2]
        })
    cursor.close()
    return result           #[{'id' : 102, 'name' : 'elon', 'course' : 'react'}, {}]


#get single student
@app.get('/students/{id}')
def get_single_student(id : int):
    try:
        cursor = connection.cursor()
        cursor.execute('SELECT * FROM STUDENTS WHERE id = %s', (id,))
        row = cursor.fetchone()
        cursor.close()
        return {
            'id' : row[0],
            'name' : row[1],
            'course' : row[2]
        }
    except:
        raise HTTPException(status_code=404, detail='ID not found!')
    
# Create student record
@app.post('/students')
def create_student_record(student: Student):
    try:
        cursor = connection.cursor()
        cursor.execute('INSERT INTO STUDENTS VALUES (%s, %s, %s)',(student.id, student.name, student.course))
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=200, detail='Student Record Sucessfully Created')           #return also work insted of raise
    except psycopg2.IntegrityError:
        connection.rollback()
        cursor.close()
        raise HTTPException(status_code=400, detail='ID Already Exist')         #return also work insted of raise
    
    
#update(full) student record
@app.put('/students/{id}')
def update_student_record(id: int, student: Student):
    cursor = connection.cursor()
    try:
        cursor.execute('UPDATE STUDENTS SET id=%s, name=%s, course=%s WHERE id=%s', (student.id, student.name, student.course, id))
        if(cursor.rowcount == 0):
            cursor.close()
            raise HTTPException(status_code=404, detail='Invalid ID')
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=200, detail='Record Updated Sucessfully')
    except psycopg2.IntegrityError:
        connection.rollback()
        cursor.close()
        raise HTTPException(status_code=400, detail='New ID Already Exists!')


#partial upadte
@app.patch('/students/{id}')
def partial_update(id: int, student: Student):
    cursor = connection.cursor()
    current_id = id
    if(student.id != None):
        cursor.execute('UPDATE STUDENTS SET id=%s WHERE id=%s', (student.id, current_id))
        current_id = student.id
    if(student.name != None):
        cursor.execute('UPDATE STUDENTS SET name=%s WHERE id=%s', (student.name, current_id))
    if(student.course != None):
        cursor.execute('UPDATE STUDENTS SET course=%s WHERE id=%s', (student.course, current_id))
    if(cursor.rowcount == 0):
        cursor.close()
        raise HTTPException(status_code=400, detail='Invalid ID')
    connection.commit()
    cursor.close()
    raise HTTPException(status_code=200, detail='Record Partially Updated')


#delete student record
@app.delete('/students/{id}')
def delete_student_record(id: int):
    cursor = connection.cursor()
    cursor.execute('DELETE FROM STUDENTS WHERE id = %s', (id,))
    if cursor.rowcount == 0:
        connection.rollback()
        cursor.close()
        raise HTTPException(status_code=404, detail='ID not found!')
    connection.commit()
    cursor.close()
    return {'detail': 'Student deleted successfully'}