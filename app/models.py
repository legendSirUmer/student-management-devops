from datetime import datetime, timezone
from app import db


class Student(db.Model):
    """Database model representing a university student."""

    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    roll_number = db.Column(db.String(32), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    department = db.Column(db.String(80), nullable=False)
    semester = db.Column(db.Integer, nullable=False, default=1)
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "roll_number": self.roll_number,
            "name": self.name,
            "email": self.email,
            "department": self.department,
            "semester": self.semester,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
