from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()


def utc_now():
    """Return timezone-naive UTC datetime compatible with SQLite and PostgreSQL."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Student(db.Model):
    """Registered college student account."""

    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    register_number = db.Column(db.String(40), unique=True, nullable=False, index=True)
    department = db.Column(db.String(80), nullable=False)
    academic_year = db.Column(db.String(30), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    phone_number = db.Column(db.String(20), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    registrations = db.relationship(
        "SportsRegistration",
        back_populates="student",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )
    contact_messages = db.relationship(
        "ContactMessage",
        back_populates="student",
        lazy="dynamic",
    )

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    def __repr__(self):
        return f"<Student {self.register_number} ({self.full_name})>"


class Admin(db.Model):
    """Sports club administrator account."""

    __tablename__ = "admins"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role_title = db.Column(db.String(80), default="Sports Club Administrator", nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    def __repr__(self):
        return f"<Admin {self.email}>"


class Sport(db.Model):
    """Sport offered by Teen Titans Sports Club."""

    __tablename__ = "sports"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    category = db.Column(db.String(60), nullable=False)
    description = db.Column(db.Text, nullable=False)
    image_path = db.Column(db.String(255), nullable=False)
    is_popular = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    registrations = db.relationship(
        "SportsRegistration",
        back_populates="sport",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )
    events = db.relationship(
        "Event",
        back_populates="sport",
        lazy="dynamic",
    )

    def __repr__(self):
        return f"<Sport {self.name}>"


class SportsRegistration(db.Model):
    """Student registration for a specific sport."""

    __tablename__ = "sports_registrations"
    __table_args__ = (
        db.UniqueConstraint("student_id", "sport_id", name="uq_student_sport_registration"),
    )

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    sport_id = db.Column(
        db.Integer,
        db.ForeignKey("sports.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    student_name = db.Column(db.String(120), nullable=False)
    register_number = db.Column(db.String(40), nullable=False)
    department = db.Column(db.String(80), nullable=False)
    academic_year = db.Column(db.String(30), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    phone_number = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(30), default="Pending", nullable=False)
    admin_remarks = db.Column(db.String(255), nullable=True)
    registered_at = db.Column(db.DateTime, default=utc_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    student = db.relationship("Student", back_populates="registrations")
    sport = db.relationship("Sport", back_populates="registrations")

    def __repr__(self):
        return f"<SportsRegistration student={self.student_id} sport={self.sport_id} status={self.status}>"


class Event(db.Model):
    """Upcoming or scheduled sports club event."""

    __tablename__ = "events"

    id = db.Column(db.Integer, primary_key=True)
    event_name = db.Column(db.String(150), nullable=False)
    sport_id = db.Column(
        db.Integer,
        db.ForeignKey("sports.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    sport_name = db.Column(db.String(100), nullable=False)
    event_date = db.Column(db.Date, nullable=False, index=True)
    event_time = db.Column(db.String(50), nullable=True)
    venue = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    registration_info = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    sport = db.relationship("Sport", back_populates="events")

    def __repr__(self):
        return f"<Event {self.event_name} ({self.event_date})>"


class ContactMessage(db.Model):
    """Contact form inquiry submitted by visitors or students."""

    __tablename__ = "contact_messages"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    subject = db.Column(db.String(180), nullable=False)
    message = db.Column(db.Text, nullable=False)
    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.id", ondelete="SET NULL"),
        nullable=True,
    )
    is_read = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    student = db.relationship("Student", back_populates="contact_messages")

    def __repr__(self):
        return f"<ContactMessage {self.subject} from {self.email}>"
