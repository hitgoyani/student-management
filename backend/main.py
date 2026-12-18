from fastapi import FastAPI, HTTPException
import psycopg2
from pydantic import BaseModel

app = FastAPI()



connection = psycopg2.connect(
    host = 'localhost',
    port = '5432',
    database = 'postgres',
    user = 'postgres',
    password = 'hit'
)

class Student(BaseModel):
    id: int
    name: str
    course: str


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
        raise HTTPException(status_code=200, detail='Student Record Sucessfully Created')
    except psycopg2.IntegrityError:
        connection.rollback()
        raise HTTPException(status_code=400, detail='ID Already Exist')
#update student record 
@app.put('/students/{id}')
def update_student_record(id: int, student: Student):
    try:
        cursor = connection.cursor()
        cursor.execute('UPDATE STUDENTS SET name = %s, course = %s WHERE id = %s', (student.name, student.course, id))
        if(cursor.rowcount == 0):
            cursor.close()  
            raise HTTPException(status_code=404, detail='ID not found!')
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=200, detail='Student Record Successfully Updated')
    except:
        connection.rollback()
        raise HTTPException(status_code=400, detail='Invalid Request')

        