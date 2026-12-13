from flask import Blueprint, current_app, jsonify, render_template, request
from sqlalchemy.exc import IntegrityError
from app import db
from app.models import Student

bp = Blueprint("main", __name__)


def _validate_student_payload(data, is_update=False):
    """Validate incoming student data and return (cleaned_data, error_message)."""
    required_fields = ["roll_number", "name", "email", "department", "semester"]
    if not data or not isinstance(data, dict):
        return None, "Invalid JSON payload."

    cleaned = {}
    for field in required_fields:
        if field in data and data[field] is not None:
            if field == "semester":
                try:
                    sem = int(data[field])
                except (ValueError, TypeError):
                    return None, "Semester must be an integer between 1 and 8."
                if sem < 1 or sem > 8:
                    return None, "Semester must be between 1 and 8."
                cleaned[field] = sem
            else:
                val = str(data[field]).strip()
                if not val:
                    return None, f"Field '{field}' cannot be empty."
                cleaned[field] = val
        elif not is_update:
            return None, f"Missing required field: '{field}'."

    if "email" in cleaned and "@" not in cleaned["email"]:
        return None, "Please provide a valid email address."

    return cleaned, None


@bp.route("/")
def index():
    """Render the Student Management System web interface."""
    students = Student.query.order_by(Student.id.desc()).all()
    return render_template(
        "index.html",
        students=students,
        app_version=current_app.config.get("APP_VERSION", "v1.0.0"),
        app_env=current_app.config.get("APP_ENVIRONMENT", "development"),
    )


@bp.route("/health", methods=["GET"])
def health():
    """Health check endpoint for Docker, CI, and monitoring."""
    total = Student.query.count()
    return jsonify(
        {
            "status": "healthy",
            "version": current_app.config.get("APP_VERSION", "v2.0.0"),
            "environment": current_app.config.get("APP_ENVIRONMENT", "development"),
            "total_students": total,
        }
    ), 200


@bp.route("/api/stats", methods=["GET"])
def get_stats():
    """Return summary enrollment analytics for the v2.0.0 dashboard."""
    students = Student.query.all()
    total = len(students)
    departments = len({s.department for s in students})
    avg_semester = round(sum(s.semester for s in students) / total, 1) if total else 0.0
    return jsonify(
        {
            "total_students": total,
            "departments_count": departments,
            "avg_semester": avg_semester,
            "version": current_app.config.get("APP_VERSION", "v2.0.0"),
        }
    ), 200


@bp.route("/api/students", methods=["GET"])
def get_students():
    """View all students with optional search query and department filter."""
    query = Student.query
    search = request.args.get("q", "").strip()
    department = request.args.get("department", "").strip()

    if search:
        like_pattern = f"%{search}%"
        query = query.filter(
            db.or_(
                Student.name.ilike(like_pattern),
                Student.roll_number.ilike(like_pattern),
                Student.email.ilike(like_pattern),
            )
        )
    if department:
        query = query.filter(Student.department == department)

    students = query.order_by(Student.id.desc()).all()
    return jsonify([student.to_dict() for student in students]), 200


@bp.route("/api/students/<int:student_id>", methods=["GET"])
def get_student(student_id):
    """Retrieve a single student by ID."""
    student = db.session.get(Student, student_id)
    if student is None:
        return jsonify({"error": "Student not found."}), 404
    return jsonify(student.to_dict()), 200


@bp.route("/api/students", methods=["POST"])
def create_student():
    """Add a new student."""
    data = request.get_json(silent=True)
    cleaned, error = _validate_student_payload(data, is_update=False)
    if error:
        return jsonify({"error": error}), 400

    student = Student(**cleaned)
    db.session.add(student)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(
            {"error": "A student with that roll number or email already exists."}
        ), 409

    return jsonify(student.to_dict()), 201


@bp.route("/api/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    """Update an existing student's information."""
    student = db.session.get(Student, student_id)
    if student is None:
        return jsonify({"error": "Student not found."}), 404

    data = request.get_json(silent=True)
    cleaned, error = _validate_student_payload(data, is_update=True)
    if error:
        return jsonify({"error": error}), 400
    if not cleaned:
        return jsonify({"error": "No valid fields provided for update."}), 400

    for key, value in cleaned.items():
        setattr(student, key, value)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(
            {"error": "Roll number or email conflicts with an existing student."}
        ), 409

    return jsonify(student.to_dict()), 200


@bp.route("/api/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    """Delete a student by ID."""
    student = db.session.get(Student, student_id)
    if student is None:
        return jsonify({"error": "Student not found."}), 404

    db.session.delete(student)
    db.session.commit()
    return jsonify({"message": f"Student {student_id} deleted successfully."}), 200
