from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI(
    title="Course Management API",
    description="API quản lý khóa học - Bài tập thực hành 1",
    version="1.0.0"
)

class CourseSchema(BaseModel):
    code: str = Field(..., description="Mã khóa học (Ví dụ: PY101)")
    name: str = Field(..., min_length=2, description="Tên khóa học")
    duration: int = Field(..., gt=0, description="Thời lượng khóa học (giờ)")
    fee: int = Field(..., ge=0, description="Học phí khóa học (VND)")

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]

@app.post("/courses", tags=["Courses"], status_code=status.HTTP_201_CREATED)
def create_course(payload: CourseSchema):
    new_id = max([c["id"] for c in courses], default=0) + 1
    new_course = {"id": new_id, **payload.model_dump()}
    courses.append(new_course)
    
    return {
        "status_code": 201,
        "message": "Thêm khóa học thành công",
        "data": new_course
    }

@app.get("/courses", tags=["Courses"])
def get_courses(
    keyword: str | None = None,
    min_fee: int | None = None,
    max_fee: int | None = None
):
    result = courses
    
    if keyword:
        keyword_lower = keyword.lower()
        result = [
            c for c in result 
            if keyword_lower in c["name"].lower() or keyword_lower in c["code"].lower()
        ]
        
    if min_fee is not None:
        result = [c for c in result if c["fee"] >= min_fee]
        
    if max_fee is not None:
        result = [c for c in result if c["fee"] <= max_fee]
        
    return {
        "status_code": 200,
        "message": "Lấy danh sách khóa học thành công",
        "data": result
    }

@app.get("/courses/{course_id}", tags=["Courses"])
def get_course_detail(course_id: int):
    course = next((c for c in courses if c["id"] == course_id), None)
    
    if not course:
        raise HTTPException(status_code=404, detail="Không tìm thấy khóa học")
        
    return {
        "status_code": 200,
        "message": "Lấy chi tiết khóa học thành công",
        "data": course
    }

@app.put("/courses/{course_id}", tags=["Courses"])
def update_course(course_id: int, payload: CourseSchema):
    for index, course in enumerate(courses):
        if course["id"] == course_id:
            courses[index].update(payload.model_dump())
            courses[index]["id"] = course_id
            return {
                "status_code": 200,
                "message": "Cập nhật khóa học thành công",
                "data": courses[index]
            }
            
    raise HTTPException(status_code=404, detail="Không tìm thấy khóa học")

@app.delete("/courses/{course_id}", tags=["Courses"])
def delete_course(course_id: int):
    for index, course in enumerate(courses):
        if course["id"] == course_id:
            courses.pop(index)
            return 
            
    raise HTTPException(status_code=404, detail="Không tìm thấy khóa học")