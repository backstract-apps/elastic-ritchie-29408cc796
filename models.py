from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AiAnalysisLogs(Base):
    __tablename__ = "ai_analysis_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    issue_id = Column(Integer)
    triggered_by_id = Column(Integer)
    analysis_type = Column(String)
    input_snapshot = Column(String, nullable=True)
    result_payload = Column(String, nullable=True)
    confidence_score = Column(Float, nullable=True)
    model_version = Column(String, nullable=True)
    processing_ms = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Comments(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    issue_id = Column(Integer)
    user_id = Column(Integer)
    parent_comment_id = Column(Integer, nullable=True)
    body = Column(String)
    is_edited = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class IssueAttachments(Base):
    __tablename__ = "issue_attachments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    issue_id = Column(Integer)
    uploaded_by_id = Column(Integer)
    file_name = Column(String)
    file_url = Column(String)
    file_type = Column(String, nullable=True)
    file_size_bytes = Column(Integer, nullable=True)
    annotation_data = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class IssueHistory(Base):
    __tablename__ = "issue_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    issue_id = Column(Integer)
    changed_by_id = Column(Integer)
    field_name = Column(String)
    old_value = Column(String, nullable=True)
    new_value = Column(String, nullable=True)
    change_note = Column(String, nullable=True)
    changed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class IssueLabelAssignments(Base):
    __tablename__ = "issue_label_assignments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    issue_id = Column(Integer)
    label_id = Column(Integer)
    assigned_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class IssueLabels(Base):
    __tablename__ = "issue_labels"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer)
    name = Column(String)
    color = Column(String)
    description = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class IssueLinks(Base):
    __tablename__ = "issue_links"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_issue_id = Column(Integer)
    target_issue_id = Column(Integer)
    link_type = Column(String)
    created_by_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Issues(Base):
    __tablename__ = "issues"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer)
    sprint_id = Column(Integer, nullable=True)
    reporter_id = Column(Integer)
    assignee_id = Column(Integer, nullable=True)
    bug_code = Column(String)
    title = Column(String)
    description = Column(String, nullable=True)
    status = Column(String)
    severity = Column(String)
    priority = Column(String)
    issue_type = Column(String)
    story_points = Column(Integer, nullable=True)
    ai_analysis = Column(String, nullable=True)
    sla_breach_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    due_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    resolved_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NotificationPreferences(Base):
    __tablename__ = "notification_preferences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    preferences = Column(String)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipient_id = Column(Integer)
    actor_id = Column(Integer, nullable=True)
    issue_id = Column(Integer, nullable=True)
    notification_type = Column(String)
    title = Column(String)
    body = Column(String, nullable=True)
    is_read = Column(Integer)
    delivery_channel = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    read_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PresenceSessions(Base):
    __tablename__ = "presence_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    issue_id = Column(Integer)
    session_token = Column(String)
    last_seen_at_dt = Column(DateTime, server_default=text_sql("now()"))
    started_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ProjectMembers(Base):
    __tablename__ = "project_members"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer)
    user_id = Column(Integer)
    role = Column(String)
    joined_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Projects(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    owner_id = Column(Integer)
    name = Column(String)
    slug = Column(String)
    description = Column(String, nullable=True)
    icon = Column(String, nullable=True)
    color = Column(String, nullable=True)
    settings = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SavedFilters(Base):
    __tablename__ = "saved_filters"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    project_id = Column(Integer, nullable=True)
    name = Column(String)
    filter_config = Column(String)
    is_shared = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SprintVelocitySnapshots(Base):
    __tablename__ = "sprint_velocity_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sprint_id = Column(Integer)
    snapshot_date = Column(String)
    total_points = Column(Integer)
    completed_points = Column(Integer)
    remaining_points = Column(Integer)
    open_issue_count = Column(Integer)
    closed_issue_count = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Sprints(Base):
    __tablename__ = "sprints"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer)
    name = Column(String)
    status = Column(String)
    goal = Column(String, nullable=True)
    velocity_points = Column(Integer, nullable=True)
    ai_health_summary = Column(String, nullable=True)
    start_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    end_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Webhooks(Base):
    __tablename__ = "webhooks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer)
    created_by_id = Column(Integer)
    name = Column(String)
    url = Column(String)
    secret_token = Column(String, nullable=True)
    events = Column(String)
    is_active = Column(Integer)
    last_triggered_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


