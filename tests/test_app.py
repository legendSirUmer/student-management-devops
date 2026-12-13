import pytest
from app import create_app, db


@pytest.fixture()
def client():
    """Create a fresh Flask test client backed by an in-memory SQLite database."""
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "APP_VERSION": "v1.0.0-test",
            "APP_ENVIRONMENT": "testing",
        }
    )

    with app.test_client() as test_client:
        yield test_client

    with app.app_context():
        db.session.remove()
        db.drop_all()


def _sample_student(
    roll_number="02-131232-001",
    name="Umer Hussain",
    email="umer.hussain@bahria.edu.pk",
    department="Software Engineering",
    semester=7,
):
    return {
        "roll_number": roll_number,
        "name": name,
        "email": email,
        "department": department,
        "semester": semester,
    }


def test_health_endpoint(client):
    """Verify the /health endpoint returns healthy status and metadata."""
    res = client.get("/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "healthy"
    assert data["version"] == "v1.0.0-test"
    assert data["total_students"] == 0


def test_index_page_renders(client):
    """Verify the main HTML web interface loads cleanly."""
    res = client.get("/")
    assert res.status_code == 200
    assert b"Student Management System" in res.data


def test_add_student(client):
    """Test Case 1: Add a new student via POST /api/students."""
    payload = _sample_student()
    res = client.post("/api/students", json=payload)
    assert res.status_code == 201
    created = res.get_json()
    assert created["id"] is not None
    assert created["roll_number"] == payload["roll_number"]
    assert created["name"] == payload["name"]
    assert created["department"] == payload["department"]
    assert created["semester"] == 7


def test_view_all_students(client):
    """Test Case 2: View all students via GET /api/students."""
    client.post("/api/students", json=_sample_student())
    client.post(
        "/api/students",
        json=_sample_student(
            roll_number="02-131232-002",
            name="Ayesha Khan",
            email="ayesha.khan@bahria.edu.pk",
            department="Computer Science",
            semester=5,
        ),
    )

    res = client.get("/api/students")
    assert res.status_code == 200
    students = res.get_json()
    assert len(students) == 2
    names = {s["name"] for s in students}
    assert names == {"Umer Hussain", "Ayesha Khan"}


def test_update_student(client):
    """Test Case 3: Update an existing student's information via PUT /api/students/<id>."""
    create_res = client.post("/api/students", json=_sample_student())
    student_id = create_res.get_json()["id"]

    update_payload = {
        "name": "Umer Hussain Updated",
        "department": "Artificial Intelligence",
        "semester": 8,
    }
    res = client.put(f"/api/students/{student_id}", json=update_payload)
    assert res.status_code == 200
    updated = res.get_json()
    assert updated["name"] == "Umer Hussain Updated"
    assert updated["department"] == "Artificial Intelligence"
    assert updated["semester"] == 8

    # Verify persistence via GET
    get_res = client.get(f"/api/students/{student_id}")
    assert get_res.status_code == 200
    assert get_res.get_json()["name"] == "Umer Hussain Updated"


def test_delete_student(client):
    """Test Case 4: Delete a student via DELETE /api/students/<id>."""
    create_res = client.post("/api/students", json=_sample_student())
    student_id = create_res.get_json()["id"]

    del_res = client.delete(f"/api/students/{student_id}")
    assert del_res.status_code == 200
    assert "deleted successfully" in del_res.get_json()["message"]

    # Confirm the student no longer exists
    get_res = client.get(f"/api/students/{student_id}")
    assert get_res.status_code == 404


def test_duplicate_roll_number_rejected(client):
    """Verify duplicate roll numbers return HTTP 409 Conflict."""
    first = client.post("/api/students", json=_sample_student())
    assert first.status_code == 201

    duplicate = client.post(
        "/api/students",
        json=_sample_student(email="different@bahria.edu.pk"),
    )
    assert duplicate.status_code == 409


def test_invalid_student_payload_rejected(client):
    """Verify invalid semester and missing required fields return HTTP 400."""
    bad_semester = client.post("/api/students", json=_sample_student(semester=12))
    assert bad_semester.status_code == 400

    missing_name = client.post(
        "/api/students",
        json={"roll_number": "02-131232-099", "email": "x@y.com"},
    )
    assert missing_name.status_code == 400


def test_search_students(client):
    """Verify search query filters students by name or roll number."""
    client.post("/api/students", json=_sample_student())
    client.post(
        "/api/students",
        json=_sample_student(
            roll_number="02-131232-010",
            name="Bilal Ahmed",
            email="bilal.ahmed@bahria.edu.pk",
            department="Computer Science",
            semester=6,
        ),
    )

    res = client.get("/api/students?q=Bilal")
    assert res.status_code == 200
    data = res.get_json()
    assert len(data) == 1
    assert data[0]["roll_number"] == "02-131232-010"


def test_filter_students_by_department(client):
    """Verify department filter returns only matching department students."""
    client.post("/api/students", json=_sample_student(department="Software Engineering"))
    client.post(
        "/api/students",
        json=_sample_student(
            roll_number="02-131232-020",
            name="Sara Malik",
            email="sara.malik@bahria.edu.pk",
            department="Data Science",
            semester=4,
        ),
    )

    res = client.get("/api/students?department=Data%20Science")
    assert res.status_code == 200
    data = res.get_json()
    assert len(data) == 1
    assert data[0]["name"] == "Sara Malik"


def test_stats_endpoint(client):
    """Verify the v2.0.0 /api/stats endpoint returns accurate enrollment metrics."""
    client.post("/api/students", json=_sample_student(semester=7))
    client.post(
        "/api/students",
        json=_sample_student(
            roll_number="02-131232-030",
            name="Hamza Tariq",
            email="hamza.tariq@bahria.edu.pk",
            department="Computer Science",
            semester=5,
        ),
    )

    res = client.get("/api/stats")
    assert res.status_code == 200
    stats = res.get_json()
    assert stats["total_students"] == 2
    assert stats["departments_count"] == 2
    assert stats["avg_semester"] == 6.0
