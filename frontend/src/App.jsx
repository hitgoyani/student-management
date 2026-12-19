import { useEffect, useState } from 'react'
import './App.css'
import axios from 'axios'


function App() {
  const [students, setStudents] = useState([])
  const [id, setId] = useState('')         //age = 0  //age = 24
  const [name, setName] = useState('')
  const [course, setCourse] = useState('')
  const [isEdit, setIsEdit] = useState(false)
  const [editId, setEditId] = useState('')

  const BASE_URL = 'https://student-management-jxnb.onrender.com'


  // console.log(id, name, course)

  async function fetchAllStudents() {
    const responce = await axios.get(`${BASE_URL}/students`)          // print result 2 times
    const result = responce.data
    setStudents(result)                     // print result 2 times
  }

  // useEffect(function, array)
  useEffect(() => {
    fetchAllStudents()
  }, [])

  function saveId(event) {
    setId(event.target.value)
  }
  function saveName(event) {
    setName(event.target.value)
  }
  function saveCourse(event) {
    setCourse(event.target.value)
  }
  async function submitForm(event) {
    event.preventDefault()
    if (isEdit) {
      const response = await axios.put(`${BASE_URL}/students/${editId}`, { id: Number(id), name: name, course: course })
      window.alert(response.data.detail)
      setIsEdit(false)
      setEditId('')
    } else {
      const response = await axios.post(`${BASE_URL}/students`, { id: Number(id), name: name, course: course })
      window.alert(response.data.detail)
    }
    setId('')
    setName('')
    setCourse('')
    fetchAllStudents()
  }
  function editData(s) {
    setEditId(s.id)
    setId(s.id)
    setName(s.name)
    setCourse(s.course)
    setIsEdit(true)
  }
  async function deleteData(id) {
    const response = await axios.delete(`${BASE_URL}/students/${id}`)
    fetchAllStudents()// showing latest data
    window.alert(response.data.detail)
  }


  return (
    <div className='container'>
      <h1>Student Management System</h1>
      <form className='student-form' onSubmit={submitForm}>
        <input type="number" placeholder='ID' onChange={saveId} value={id} />
        <input type="text" placeholder='Name' onChange={saveName} value={name} />
        <input type="text" placeholder='Course' onChange={saveCourse} value={course} />
        <button type="submit">{isEdit ? 'Update' : 'Submit'}</button>
      </form>
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Course</th>
            <th>Edit</th>
            <th>Delete</th>
          </tr>
        </thead>
        <tbody>
          {students.map((s) => {
            return (
              <tr key={s.id}>
                <td>{s.id}</td>
                <td>{s.name}</td>
                <td>{s.course}</td>
                <td><button className='edit-btn' onClick={() => { editData(s) }}>Edit</button></td>
                <td><button className='delete-btn' onClick={() => { deleteData(s.id) }}>Delete</button></td>
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}


export default App