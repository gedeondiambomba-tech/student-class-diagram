from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from student_system import Course, Student

app = FastAPI(title="Student System API")

students: dict[str, Student] = {}


class StudentCreate(BaseModel):
    student_id: str
    name: str
    email: str


class EnrollRequest(BaseModel):
    course_code: str
    title: str


@app.get("/students")
def list_students():
    return [
        {
            "student_id": s.student_id,
            "name": s.name,
            "email": s.email,
            "courses": s.list_courses(),
        }
        for s in students.values()
    ]


@app.get("/students/{student_id}")
def get_student(student_id: str):
    student = students.get(student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return {
        "student_id": student.student_id,
        "name": student.name,
        "email": student.email,
        "courses": student.list_courses(),
    }


@app.post("/students", status_code=201)
def create_student(payload: StudentCreate):
    if payload.student_id in students:
        raise HTTPException(status_code=400, detail="Student ID already exists")
    try:
        student = Student(payload.student_id, payload.name, payload.email)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    students[student.student_id] = student
    return {
        "student_id": student.student_id,
        "name": student.name,
        "email": student.email,
        "courses": student.list_courses(),
    }


@app.post("/students/{student_id}/enroll", status_code=201)
def enroll_student(student_id: str, payload: EnrollRequest):
    student = students.get(student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    try:
        course = Course(payload.course_code, payload.title)
        student.enroll(course)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "student_id": student.student_id,
        "courses": student.list_courses(),
    } 
@app.get("/", response_class=HTMLResponse)
def ui_home():
    return """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Student System UI</title>
  <style>
    body {
      font-family: Arial, sans-serif;
      max-width: 820px;
      margin: 32px auto;
      padding: 0 16px;
    }
    .grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 16px;
      margin-bottom: 20px;
    }
    .card {
      border: 1px solid #ccc;
      border-radius: 8px;
      padding: 16px;
    }
    input {
      width: 100%;
      padding: 8px;
      margin: 6px 0 10px;
      box-sizing: border-box;
    }
    button {
      padding: 8px 14px;
      cursor: pointer;
    }
    #msg {
      margin: 12px 0;
      padding: 10px;
      border-radius: 6px;
      font-weight: bold;
    }
    .ok {
      background: #e6f6ec;
      color: #135e29;
    }
    .err {
      background: #fdecec;
      color: #8a1c1c;
    }
    pre {
      background: #f5f5f5;
      padding: 12px;
      border-radius: 6px;
      overflow: auto;
    }
  </style>
</head>
<body>
  <h1>Student System</h1>
  <div id="msg"></div>

  <div class="grid">
    <div class="card">
      <h3>Create Student</h3>
      <input id="stu_id" placeholder="student_id (e.g. STU-101)" />
      <input id="stu_name" placeholder="name (e.g. Maya Lin)" />
      <input id="stu_email" placeholder="email (e.g. maya.lin@example.edu)" />
      <button onclick="createStudent()">Create</button>
    </div>

    <div class="card">
      <h3>Enroll in Course</h3>
      <input id="enr_stu_id" placeholder="student_id (e.g. STU-101)" />
      <input id="course_code" placeholder="course_code (e.g. CS101)" />
      <input id="course_title" placeholder="title (e.g. Introduction to Programming)" />
      <button onclick="enrollCourse()">Enroll</button>
    </div>
  </div>

  <h3>Students & Courses</h3>
  <button onclick="loadStudents()">Refresh</button>
  <pre id="list"></pre>

  <script>
    function showMsg(text, ok = true) {
      const el = document.getElementById("msg");
      el.textContent = text;
      el.className = ok ? "ok" : "err";
    }

    async function createStudent() {
      const body = {
        student_id: document.getElementById("stu_id").value,
        name: document.getElementById("stu_name").value,
        email: document.getElementById("stu_email").value
      };
      const res = await fetch("/students", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body)
      });
      const data = await res.json();
      if (!res.ok) return showMsg("Error " + res.status + ": " + data.detail, false);
      showMsg("Student created (" + res.status + ")", true);
      document.getElementById("enr_stu_id").value = body.student_id;
      loadStudents();
    }

    async function enrollCourse() {
      const id = document.getElementById("enr_stu_id").value;
      const body = {
        course_code: document.getElementById("course_code").value,
        title: document.getElementById("course_title").value
      };
      const res = await fetch(`/students/${encodeURIComponent(id)}/enroll`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body)
      });
      const data = await res.json();
      if (!res.ok) return showMsg("Error " + res.status + ": " + data.detail, false);
      showMsg("Enrollment successful (" + res.status + ")", true);
      loadStudents();
    }

    async function loadStudents() {
      const res = await fetch("/students");
      const data = await res.json();
      document.getElementById("list").textContent = JSON.stringify(data, null, 2);
    }

    loadStudents();
  </script>
</body>
</html>
"""
