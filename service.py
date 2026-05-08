from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_sprints(
    request: Request,
    db: Session,
):

    query = db.query(models.Sprints)

    sprints_all = query.all()
    sprints_all = (
        [new_data.to_dict() for new_data in sprints_all] if sprints_all else sprints_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sprints_all": sprints_all},
    }
    return res


async def get_sprints_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sprints)
    query = query.filter(and_(models.Sprints.id == id))

    sprints_one = query.first()

    sprints_one = (
        (
            sprints_one.to_dict()
            if hasattr(sprints_one, "to_dict")
            else vars(sprints_one)
        )
        if sprints_one
        else sprints_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sprints_one": sprints_one},
    }
    return res


async def post_sprints(
    request: Request,
    db: Session,
    raw_data: schemas.PostSprints,
):
    project_id: Union[int, float] = raw_data.project_id
    name: str = raw_data.name
    status: str = raw_data.status
    goal: str = raw_data.goal
    velocity_points: Union[int, float] = raw_data.velocity_points
    ai_health_summary: str = raw_data.ai_health_summary
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "goal": goal,
        "name": name,
        "status": status,
        "project_id": project_id,
        "end_date_dt": end_date_dt,
        "created_at_dt": created_at_dt,
        "start_date_dt": start_date_dt,
        "velocity_points": velocity_points,
        "ai_health_summary": ai_health_summary,
    }
    new_sprints = models.Sprints(**record_to_be_added)
    db.add(new_sprints)
    db.commit()
    db.refresh(new_sprints)
    sprints_inserted_record = new_sprints.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sprints_inserted_record": sprints_inserted_record},
    }
    return res


async def put_sprints_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSprintsId,
):
    id: str = raw_data.id
    project_id: Union[int, float] = raw_data.project_id
    name: str = raw_data.name
    status: str = raw_data.status
    goal: str = raw_data.goal
    velocity_points: Union[int, float] = raw_data.velocity_points
    ai_health_summary: str = raw_data.ai_health_summary
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Sprints)
    query = query.filter(and_(models.Sprints.id == id))
    sprints_edited_record = query.first()

    if sprints_edited_record:
        for key, value in {
            "id": id,
            "goal": goal,
            "name": name,
            "status": status,
            "project_id": project_id,
            "end_date_dt": end_date_dt,
            "created_at_dt": created_at_dt,
            "start_date_dt": start_date_dt,
            "velocity_points": velocity_points,
            "ai_health_summary": ai_health_summary,
        }.items():
            setattr(sprints_edited_record, key, value)

        db.commit()

        db.refresh(sprints_edited_record)

        sprints_edited_record = (
            sprints_edited_record.to_dict()
            if hasattr(sprints_edited_record, "to_dict")
            else vars(sprints_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sprints_edited_record": sprints_edited_record},
    }
    return res


async def get_sprint_velocity_snapshots(
    request: Request,
    db: Session,
):

    query = db.query(models.SprintVelocitySnapshots)

    sprint_velocity_snapshots_all = query.all()
    sprint_velocity_snapshots_all = (
        [new_data.to_dict() for new_data in sprint_velocity_snapshots_all]
        if sprint_velocity_snapshots_all
        else sprint_velocity_snapshots_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sprint_velocity_snapshots_all": sprint_velocity_snapshots_all},
    }
    return res


async def get_sprint_velocity_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SprintVelocitySnapshots)
    query = query.filter(and_(models.SprintVelocitySnapshots.id == id))

    sprint_velocity_snapshots_one = query.first()

    sprint_velocity_snapshots_one = (
        (
            sprint_velocity_snapshots_one.to_dict()
            if hasattr(sprint_velocity_snapshots_one, "to_dict")
            else vars(sprint_velocity_snapshots_one)
        )
        if sprint_velocity_snapshots_one
        else sprint_velocity_snapshots_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sprint_velocity_snapshots_one": sprint_velocity_snapshots_one},
    }
    return res


async def post_sprint_velocity_snapshots(
    request: Request,
    db: Session,
    raw_data: schemas.PostSprintVelocitySnapshots,
):
    sprint_id: Union[int, float] = raw_data.sprint_id
    snapshot_date: str = convert_to_datetime(raw_data.snapshot_date)
    total_points: Union[int, float] = raw_data.total_points
    completed_points: Union[int, float] = raw_data.completed_points
    remaining_points: Union[int, float] = raw_data.remaining_points
    open_issue_count: Union[int, float] = raw_data.open_issue_count
    closed_issue_count: Union[int, float] = raw_data.closed_issue_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "sprint_id": sprint_id,
        "total_points": total_points,
        "created_at_dt": created_at_dt,
        "snapshot_date": snapshot_date,
        "completed_points": completed_points,
        "open_issue_count": open_issue_count,
        "remaining_points": remaining_points,
        "closed_issue_count": closed_issue_count,
    }
    new_sprint_velocity_snapshots = models.SprintVelocitySnapshots(**record_to_be_added)
    db.add(new_sprint_velocity_snapshots)
    db.commit()
    db.refresh(new_sprint_velocity_snapshots)
    sprint_velocity_snapshots_inserted_record = new_sprint_velocity_snapshots.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "sprint_velocity_snapshots_inserted_record": sprint_velocity_snapshots_inserted_record
        },
    }
    return res


async def get_saved_filters(
    request: Request,
    db: Session,
):

    query = db.query(models.SavedFilters)

    saved_filters_all = query.all()
    saved_filters_all = (
        [new_data.to_dict() for new_data in saved_filters_all]
        if saved_filters_all
        else saved_filters_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_filters_all": saved_filters_all},
    }
    return res


async def get_saved_filters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavedFilters)
    query = query.filter(and_(models.SavedFilters.id == id))

    saved_filters_one = query.first()

    saved_filters_one = (
        (
            saved_filters_one.to_dict()
            if hasattr(saved_filters_one, "to_dict")
            else vars(saved_filters_one)
        )
        if saved_filters_one
        else saved_filters_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_filters_one": saved_filters_one},
    }
    return res


async def post_saved_filters(
    request: Request,
    db: Session,
    raw_data: schemas.PostSavedFilters,
):
    user_id: Union[int, float] = raw_data.user_id
    project_id: Union[int, float] = raw_data.project_id
    name: str = raw_data.name
    filter_config: str = raw_data.filter_config
    is_shared: Union[int, float] = raw_data.is_shared
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "is_shared": is_shared,
        "project_id": project_id,
        "created_at_dt": created_at_dt,
        "filter_config": filter_config,
        "updated_at_dt": updated_at_dt,
    }
    new_saved_filters = models.SavedFilters(**record_to_be_added)
    db.add(new_saved_filters)
    db.commit()
    db.refresh(new_saved_filters)
    saved_filters_inserted_record = new_saved_filters.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_filters_inserted_record": saved_filters_inserted_record},
    }
    return res


async def get_issues(
    request: Request,
    db: Session,
):

    query = db.query(models.Issues)

    issues_all = query.all()
    issues_all = (
        [new_data.to_dict() for new_data in issues_all] if issues_all else issues_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issues_all": issues_all},
    }
    return res


async def get_issue_label_assignments(
    request: Request,
    db: Session,
):

    query = db.query(models.IssueLabelAssignments)

    issue_label_assignments_all = query.all()
    issue_label_assignments_all = (
        [new_data.to_dict() for new_data in issue_label_assignments_all]
        if issue_label_assignments_all
        else issue_label_assignments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issue_label_assignments_all": issue_label_assignments_all},
    }
    return res


async def get_issue_label_assignments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.IssueLabelAssignments)
    query = query.filter(and_(models.IssueLabelAssignments.id == id))

    issue_label_assignments_one = query.first()

    issue_label_assignments_one = (
        (
            issue_label_assignments_one.to_dict()
            if hasattr(issue_label_assignments_one, "to_dict")
            else vars(issue_label_assignments_one)
        )
        if issue_label_assignments_one
        else issue_label_assignments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issue_label_assignments_one": issue_label_assignments_one},
    }
    return res


async def delete_sprints_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sprints)
    query = query.filter(and_(models.Sprints.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sprints_deleted = record_to_delete.to_dict()
    else:
        sprints_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sprints_deleted": sprints_deleted},
    }
    return res


async def get_project_members(
    request: Request,
    db: Session,
):

    query = db.query(models.ProjectMembers)

    project_members_all = query.all()
    project_members_all = (
        [new_data.to_dict() for new_data in project_members_all]
        if project_members_all
        else project_members_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"project_members_all": project_members_all},
    }
    return res


async def get_project_members_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProjectMembers)
    query = query.filter(and_(models.ProjectMembers.id == id))

    project_members_one = query.first()

    project_members_one = (
        (
            project_members_one.to_dict()
            if hasattr(project_members_one, "to_dict")
            else vars(project_members_one)
        )
        if project_members_one
        else project_members_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"project_members_one": project_members_one},
    }
    return res


async def post_project_members(
    request: Request,
    db: Session,
    raw_data: schemas.PostProjectMembers,
):
    project_id: Union[int, float] = raw_data.project_id
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)

    record_to_be_added = {
        "role": role,
        "user_id": user_id,
        "project_id": project_id,
        "joined_at_dt": joined_at_dt,
    }
    new_project_members = models.ProjectMembers(**record_to_be_added)
    db.add(new_project_members)
    db.commit()
    db.refresh(new_project_members)
    project_members_inserted_record = new_project_members.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"project_members_inserted_record": project_members_inserted_record},
    }
    return res


async def put_project_members_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProjectMembersId,
):
    id: str = raw_data.id
    project_id: Union[int, float] = raw_data.project_id
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)

    query = db.query(models.ProjectMembers)
    query = query.filter(and_(models.ProjectMembers.id == id))
    project_members_edited_record = query.first()

    if project_members_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "user_id": user_id,
            "project_id": project_id,
            "joined_at_dt": joined_at_dt,
        }.items():
            setattr(project_members_edited_record, key, value)

        db.commit()

        db.refresh(project_members_edited_record)

        project_members_edited_record = (
            project_members_edited_record.to_dict()
            if hasattr(project_members_edited_record, "to_dict")
            else vars(project_members_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"project_members_edited_record": project_members_edited_record},
    }
    return res


async def delete_project_members_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProjectMembers)
    query = query.filter(and_(models.ProjectMembers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        project_members_deleted = record_to_delete.to_dict()
    else:
        project_members_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"project_members_deleted": project_members_deleted},
    }
    return res


async def put_saved_filters_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSavedFiltersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    project_id: Union[int, float] = raw_data.project_id
    name: str = raw_data.name
    filter_config: str = raw_data.filter_config
    is_shared: Union[int, float] = raw_data.is_shared
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SavedFilters)
    query = query.filter(and_(models.SavedFilters.id == id))
    saved_filters_edited_record = query.first()

    if saved_filters_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "is_shared": is_shared,
            "project_id": project_id,
            "created_at_dt": created_at_dt,
            "filter_config": filter_config,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(saved_filters_edited_record, key, value)

        db.commit()

        db.refresh(saved_filters_edited_record)

        saved_filters_edited_record = (
            saved_filters_edited_record.to_dict()
            if hasattr(saved_filters_edited_record, "to_dict")
            else vars(saved_filters_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_filters_edited_record": saved_filters_edited_record},
    }
    return res


async def delete_saved_filters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavedFilters)
    query = query.filter(and_(models.SavedFilters.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        saved_filters_deleted = record_to_delete.to_dict()
    else:
        saved_filters_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_filters_deleted": saved_filters_deleted},
    }
    return res


async def get_issues_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Issues)
    query = query.filter(and_(models.Issues.id == id))

    issues_one = query.first()

    issues_one = (
        (issues_one.to_dict() if hasattr(issues_one, "to_dict") else vars(issues_one))
        if issues_one
        else issues_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issues_one": issues_one},
    }
    return res


async def post_issues(
    request: Request,
    db: Session,
    raw_data: schemas.PostIssues,
):
    project_id: Union[int, float] = raw_data.project_id
    sprint_id: Union[int, float] = raw_data.sprint_id
    reporter_id: Union[int, float] = raw_data.reporter_id
    assignee_id: Union[int, float] = raw_data.assignee_id
    bug_code: str = raw_data.bug_code
    title: str = raw_data.title
    description: str = raw_data.description
    status: str = raw_data.status
    severity: str = raw_data.severity
    priority: str = raw_data.priority
    issue_type: str = raw_data.issue_type
    story_points: Union[int, float] = raw_data.story_points
    ai_analysis: str = raw_data.ai_analysis
    sla_breach_at_dt: str = convert_to_datetime(raw_data.sla_breach_at_dt)
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "bug_code": bug_code,
        "priority": priority,
        "severity": severity,
        "sprint_id": sprint_id,
        "issue_type": issue_type,
        "project_id": project_id,
        "ai_analysis": ai_analysis,
        "assignee_id": assignee_id,
        "description": description,
        "due_date_dt": due_date_dt,
        "reporter_id": reporter_id,
        "story_points": story_points,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "resolved_at_dt": resolved_at_dt,
        "sla_breach_at_dt": sla_breach_at_dt,
    }
    new_issues = models.Issues(**record_to_be_added)
    db.add(new_issues)
    db.commit()
    db.refresh(new_issues)
    issues_inserted_record = new_issues.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issues_inserted_record": issues_inserted_record},
    }
    return res


async def put_issues_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutIssuesId,
):
    id: str = raw_data.id
    project_id: Union[int, float] = raw_data.project_id
    sprint_id: Union[int, float] = raw_data.sprint_id
    reporter_id: Union[int, float] = raw_data.reporter_id
    assignee_id: Union[int, float] = raw_data.assignee_id
    bug_code: str = raw_data.bug_code
    title: str = raw_data.title
    description: str = raw_data.description
    status: str = raw_data.status
    severity: str = raw_data.severity
    priority: str = raw_data.priority
    issue_type: str = raw_data.issue_type
    story_points: Union[int, float] = raw_data.story_points
    ai_analysis: str = raw_data.ai_analysis
    sla_breach_at_dt: str = convert_to_datetime(raw_data.sla_breach_at_dt)
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Issues)
    query = query.filter(and_(models.Issues.id == id))
    issues_edited_record = query.first()

    if issues_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "bug_code": bug_code,
            "priority": priority,
            "severity": severity,
            "sprint_id": sprint_id,
            "issue_type": issue_type,
            "project_id": project_id,
            "ai_analysis": ai_analysis,
            "assignee_id": assignee_id,
            "description": description,
            "due_date_dt": due_date_dt,
            "reporter_id": reporter_id,
            "story_points": story_points,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "resolved_at_dt": resolved_at_dt,
            "sla_breach_at_dt": sla_breach_at_dt,
        }.items():
            setattr(issues_edited_record, key, value)

        db.commit()

        db.refresh(issues_edited_record)

        issues_edited_record = (
            issues_edited_record.to_dict()
            if hasattr(issues_edited_record, "to_dict")
            else vars(issues_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issues_edited_record": issues_edited_record},
    }
    return res


async def delete_issues_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Issues)
    query = query.filter(and_(models.Issues.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        issues_deleted = record_to_delete.to_dict()
    else:
        issues_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issues_deleted": issues_deleted},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    recipient_id: Union[int, float] = raw_data.recipient_id
    actor_id: Union[int, float] = raw_data.actor_id
    issue_id: Union[int, float] = raw_data.issue_id
    notification_type: str = raw_data.notification_type
    title: str = raw_data.title
    body: str = raw_data.body
    is_read: Union[int, float] = raw_data.is_read
    delivery_channel: str = raw_data.delivery_channel
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)

    record_to_be_added = {
        "body": body,
        "title": title,
        "is_read": is_read,
        "actor_id": actor_id,
        "issue_id": issue_id,
        "read_at_dt": read_at_dt,
        "recipient_id": recipient_id,
        "created_at_dt": created_at_dt,
        "delivery_channel": delivery_channel,
        "notification_type": notification_type,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    recipient_id: Union[int, float] = raw_data.recipient_id
    actor_id: Union[int, float] = raw_data.actor_id
    issue_id: Union[int, float] = raw_data.issue_id
    notification_type: str = raw_data.notification_type
    title: str = raw_data.title
    body: str = raw_data.body
    is_read: Union[int, float] = raw_data.is_read
    delivery_channel: str = raw_data.delivery_channel
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "title": title,
            "is_read": is_read,
            "actor_id": actor_id,
            "issue_id": issue_id,
            "read_at_dt": read_at_dt,
            "recipient_id": recipient_id,
            "created_at_dt": created_at_dt,
            "delivery_channel": delivery_channel,
            "notification_type": notification_type,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def get_presence_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.PresenceSessions)

    presence_sessions_all = query.all()
    presence_sessions_all = (
        [new_data.to_dict() for new_data in presence_sessions_all]
        if presence_sessions_all
        else presence_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"presence_sessions_all": presence_sessions_all},
    }
    return res


async def get_presence_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PresenceSessions)
    query = query.filter(and_(models.PresenceSessions.id == id))

    presence_sessions_one = query.first()

    presence_sessions_one = (
        (
            presence_sessions_one.to_dict()
            if hasattr(presence_sessions_one, "to_dict")
            else vars(presence_sessions_one)
        )
        if presence_sessions_one
        else presence_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"presence_sessions_one": presence_sessions_one},
    }
    return res


async def post_presence_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostPresenceSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    issue_id: Union[int, float] = raw_data.issue_id
    session_token: str = raw_data.session_token
    last_seen_at_dt: str = convert_to_datetime(raw_data.last_seen_at_dt)
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "issue_id": issue_id,
        "session_token": session_token,
        "started_at_dt": started_at_dt,
        "last_seen_at_dt": last_seen_at_dt,
    }
    new_presence_sessions = models.PresenceSessions(**record_to_be_added)
    db.add(new_presence_sessions)
    db.commit()
    db.refresh(new_presence_sessions)
    presence_sessions_inserted_record = new_presence_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "presence_sessions_inserted_record": presence_sessions_inserted_record
        },
    }
    return res


async def put_presence_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPresenceSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    issue_id: Union[int, float] = raw_data.issue_id
    session_token: str = raw_data.session_token
    last_seen_at_dt: str = convert_to_datetime(raw_data.last_seen_at_dt)
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)

    query = db.query(models.PresenceSessions)
    query = query.filter(and_(models.PresenceSessions.id == id))
    presence_sessions_edited_record = query.first()

    if presence_sessions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "issue_id": issue_id,
            "session_token": session_token,
            "started_at_dt": started_at_dt,
            "last_seen_at_dt": last_seen_at_dt,
        }.items():
            setattr(presence_sessions_edited_record, key, value)

        db.commit()

        db.refresh(presence_sessions_edited_record)

        presence_sessions_edited_record = (
            presence_sessions_edited_record.to_dict()
            if hasattr(presence_sessions_edited_record, "to_dict")
            else vars(presence_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"presence_sessions_edited_record": presence_sessions_edited_record},
    }
    return res


async def delete_presence_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PresenceSessions)
    query = query.filter(and_(models.PresenceSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        presence_sessions_deleted = record_to_delete.to_dict()
    else:
        presence_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"presence_sessions_deleted": presence_sessions_deleted},
    }
    return res


async def post_issue_label_assignments(
    request: Request,
    db: Session,
    raw_data: schemas.PostIssueLabelAssignments,
):
    issue_id: Union[int, float] = raw_data.issue_id
    label_id: Union[int, float] = raw_data.label_id
    assigned_at_dt: str = convert_to_datetime(raw_data.assigned_at_dt)

    record_to_be_added = {
        "issue_id": issue_id,
        "label_id": label_id,
        "assigned_at_dt": assigned_at_dt,
    }
    new_issue_label_assignments = models.IssueLabelAssignments(**record_to_be_added)
    db.add(new_issue_label_assignments)
    db.commit()
    db.refresh(new_issue_label_assignments)
    issue_label_assignments_inserted_record = new_issue_label_assignments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "issue_label_assignments_inserted_record": issue_label_assignments_inserted_record
        },
    }
    return res


async def put_issue_label_assignments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutIssueLabelAssignmentsId,
):
    id: str = raw_data.id
    issue_id: Union[int, float] = raw_data.issue_id
    label_id: Union[int, float] = raw_data.label_id
    assigned_at_dt: str = convert_to_datetime(raw_data.assigned_at_dt)

    query = db.query(models.IssueLabelAssignments)
    query = query.filter(and_(models.IssueLabelAssignments.id == id))
    issue_label_assignments_edited_record = query.first()

    if issue_label_assignments_edited_record:
        for key, value in {
            "id": id,
            "issue_id": issue_id,
            "label_id": label_id,
            "assigned_at_dt": assigned_at_dt,
        }.items():
            setattr(issue_label_assignments_edited_record, key, value)

        db.commit()

        db.refresh(issue_label_assignments_edited_record)

        issue_label_assignments_edited_record = (
            issue_label_assignments_edited_record.to_dict()
            if hasattr(issue_label_assignments_edited_record, "to_dict")
            else vars(issue_label_assignments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "issue_label_assignments_edited_record": issue_label_assignments_edited_record
        },
    }
    return res


async def delete_issue_label_assignments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.IssueLabelAssignments)
    query = query.filter(and_(models.IssueLabelAssignments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        issue_label_assignments_deleted = record_to_delete.to_dict()
    else:
        issue_label_assignments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issue_label_assignments_deleted": issue_label_assignments_deleted},
    }
    return res


async def put_sprint_velocity_snapshots_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSprintVelocitySnapshotsId,
):
    id: str = raw_data.id
    sprint_id: Union[int, float] = raw_data.sprint_id
    snapshot_date: str = convert_to_datetime(raw_data.snapshot_date)
    total_points: Union[int, float] = raw_data.total_points
    completed_points: Union[int, float] = raw_data.completed_points
    remaining_points: Union[int, float] = raw_data.remaining_points
    open_issue_count: Union[int, float] = raw_data.open_issue_count
    closed_issue_count: Union[int, float] = raw_data.closed_issue_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SprintVelocitySnapshots)
    query = query.filter(and_(models.SprintVelocitySnapshots.id == id))
    sprint_velocity_snapshots_edited_record = query.first()

    if sprint_velocity_snapshots_edited_record:
        for key, value in {
            "id": id,
            "sprint_id": sprint_id,
            "total_points": total_points,
            "created_at_dt": created_at_dt,
            "snapshot_date": snapshot_date,
            "completed_points": completed_points,
            "open_issue_count": open_issue_count,
            "remaining_points": remaining_points,
            "closed_issue_count": closed_issue_count,
        }.items():
            setattr(sprint_velocity_snapshots_edited_record, key, value)

        db.commit()

        db.refresh(sprint_velocity_snapshots_edited_record)

        sprint_velocity_snapshots_edited_record = (
            sprint_velocity_snapshots_edited_record.to_dict()
            if hasattr(sprint_velocity_snapshots_edited_record, "to_dict")
            else vars(sprint_velocity_snapshots_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "sprint_velocity_snapshots_edited_record": sprint_velocity_snapshots_edited_record
        },
    }
    return res


async def delete_sprint_velocity_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SprintVelocitySnapshots)
    query = query.filter(and_(models.SprintVelocitySnapshots.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sprint_velocity_snapshots_deleted = record_to_delete.to_dict()
    else:
        sprint_velocity_snapshots_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "sprint_velocity_snapshots_deleted": sprint_velocity_snapshots_deleted
        },
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaGl2YW0uc3JpdmFzdGF2YSsyQG5vdm9zdGFjay5jb20iLCAidXNlcl9pZCI6ICJhNjNhMjg3NDM5ZGI0OWIxYjVmYjBmOTI2MjYyYTdkZiIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIxIiwgInVzZXJfbmFtZSI6ICJTaGl2YW1Tcml2YXN0YXZhIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzc4ODM2MDc0LCAiZXhwaXJ5X3RpbWUiOiAxNzc4ODM2MDc0fb2zZpC8ORISQPt2JwJPb51wp5XQ_G3xxnWQuhtm13H-c1N-lIFfVoRzKbiLv880WI3cjna9DtrHRFq3-287WQ4",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_96465ac492424b329c334a4a4785cddd",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_ai_analysis_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.AiAnalysisLogs)

    ai_analysis_logs_all = query.all()
    ai_analysis_logs_all = (
        [new_data.to_dict() for new_data in ai_analysis_logs_all]
        if ai_analysis_logs_all
        else ai_analysis_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_analysis_logs_all": ai_analysis_logs_all},
    }
    return res


async def get_ai_analysis_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AiAnalysisLogs)
    query = query.filter(and_(models.AiAnalysisLogs.id == id))

    ai_analysis_logs_one = query.first()

    ai_analysis_logs_one = (
        (
            ai_analysis_logs_one.to_dict()
            if hasattr(ai_analysis_logs_one, "to_dict")
            else vars(ai_analysis_logs_one)
        )
        if ai_analysis_logs_one
        else ai_analysis_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_analysis_logs_one": ai_analysis_logs_one},
    }
    return res


async def post_ai_analysis_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostAiAnalysisLogs,
):
    issue_id: Union[int, float] = raw_data.issue_id
    triggered_by_id: Union[int, float] = raw_data.triggered_by_id
    analysis_type: str = raw_data.analysis_type
    input_snapshot: str = raw_data.input_snapshot
    result_payload: str = raw_data.result_payload
    confidence_score: float = raw_data.confidence_score
    model_version: str = raw_data.model_version
    processing_ms: Union[int, float] = raw_data.processing_ms
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "issue_id": issue_id,
        "analysis_type": analysis_type,
        "created_at_dt": created_at_dt,
        "model_version": model_version,
        "processing_ms": processing_ms,
        "input_snapshot": input_snapshot,
        "result_payload": result_payload,
        "triggered_by_id": triggered_by_id,
        "confidence_score": confidence_score,
    }
    new_ai_analysis_logs = models.AiAnalysisLogs(**record_to_be_added)
    db.add(new_ai_analysis_logs)
    db.commit()
    db.refresh(new_ai_analysis_logs)
    ai_analysis_logs_inserted_record = new_ai_analysis_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_analysis_logs_inserted_record": ai_analysis_logs_inserted_record},
    }
    return res


async def put_ai_analysis_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAiAnalysisLogsId,
):
    id: str = raw_data.id
    issue_id: Union[int, float] = raw_data.issue_id
    triggered_by_id: Union[int, float] = raw_data.triggered_by_id
    analysis_type: str = raw_data.analysis_type
    input_snapshot: str = raw_data.input_snapshot
    result_payload: str = raw_data.result_payload
    confidence_score: float = raw_data.confidence_score
    model_version: str = raw_data.model_version
    processing_ms: Union[int, float] = raw_data.processing_ms
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AiAnalysisLogs)
    query = query.filter(and_(models.AiAnalysisLogs.id == id))
    ai_analysis_logs_edited_record = query.first()

    if ai_analysis_logs_edited_record:
        for key, value in {
            "id": id,
            "issue_id": issue_id,
            "analysis_type": analysis_type,
            "created_at_dt": created_at_dt,
            "model_version": model_version,
            "processing_ms": processing_ms,
            "input_snapshot": input_snapshot,
            "result_payload": result_payload,
            "triggered_by_id": triggered_by_id,
            "confidence_score": confidence_score,
        }.items():
            setattr(ai_analysis_logs_edited_record, key, value)

        db.commit()

        db.refresh(ai_analysis_logs_edited_record)

        ai_analysis_logs_edited_record = (
            ai_analysis_logs_edited_record.to_dict()
            if hasattr(ai_analysis_logs_edited_record, "to_dict")
            else vars(ai_analysis_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_analysis_logs_edited_record": ai_analysis_logs_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def get_notification_preferences(
    request: Request,
    db: Session,
):

    query = db.query(models.NotificationPreferences)

    notification_preferences_all = query.all()
    notification_preferences_all = (
        [new_data.to_dict() for new_data in notification_preferences_all]
        if notification_preferences_all
        else notification_preferences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_all": notification_preferences_all},
    }
    return res


async def get_notification_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))

    notification_preferences_one = query.first()

    notification_preferences_one = (
        (
            notification_preferences_one.to_dict()
            if hasattr(notification_preferences_one, "to_dict")
            else vars(notification_preferences_one)
        )
        if notification_preferences_one
        else notification_preferences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_one": notification_preferences_one},
    }
    return res


async def post_notification_preferences(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotificationPreferences,
):
    user_id: Union[int, float] = raw_data.user_id
    preferences: str = raw_data.preferences
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "preferences": preferences,
        "updated_at_dt": updated_at_dt,
    }
    new_notification_preferences = models.NotificationPreferences(**record_to_be_added)
    db.add(new_notification_preferences)
    db.commit()
    db.refresh(new_notification_preferences)
    notification_preferences_inserted_record = new_notification_preferences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_preferences_inserted_record": notification_preferences_inserted_record
        },
    }
    return res


async def put_notification_preferences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationPreferencesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    preferences: str = raw_data.preferences
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))
    notification_preferences_edited_record = query.first()

    if notification_preferences_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "preferences": preferences,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(notification_preferences_edited_record, key, value)

        db.commit()

        db.refresh(notification_preferences_edited_record)

        notification_preferences_edited_record = (
            notification_preferences_edited_record.to_dict()
            if hasattr(notification_preferences_edited_record, "to_dict")
            else vars(notification_preferences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_preferences_edited_record": notification_preferences_edited_record
        },
    }
    return res


async def get_issue_links(
    request: Request,
    db: Session,
):

    query = db.query(models.IssueLinks)

    issue_links_all = query.all()
    issue_links_all = (
        [new_data.to_dict() for new_data in issue_links_all]
        if issue_links_all
        else issue_links_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issue_links_all": issue_links_all},
    }
    return res


async def get_issue_links_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.IssueLinks)
    query = query.filter(and_(models.IssueLinks.id == id))

    issue_links_one = query.first()

    issue_links_one = (
        (
            issue_links_one.to_dict()
            if hasattr(issue_links_one, "to_dict")
            else vars(issue_links_one)
        )
        if issue_links_one
        else issue_links_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issue_links_one": issue_links_one},
    }
    return res


async def post_issue_links(
    request: Request,
    db: Session,
    raw_data: schemas.PostIssueLinks,
):
    source_issue_id: Union[int, float] = raw_data.source_issue_id
    target_issue_id: Union[int, float] = raw_data.target_issue_id
    link_type: str = raw_data.link_type
    created_by_id: Union[int, float] = raw_data.created_by_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "link_type": link_type,
        "created_at_dt": created_at_dt,
        "created_by_id": created_by_id,
        "source_issue_id": source_issue_id,
        "target_issue_id": target_issue_id,
    }
    new_issue_links = models.IssueLinks(**record_to_be_added)
    db.add(new_issue_links)
    db.commit()
    db.refresh(new_issue_links)
    issue_links_inserted_record = new_issue_links.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issue_links_inserted_record": issue_links_inserted_record},
    }
    return res


async def put_issue_links_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutIssueLinksId,
):
    id: str = raw_data.id
    source_issue_id: Union[int, float] = raw_data.source_issue_id
    target_issue_id: Union[int, float] = raw_data.target_issue_id
    link_type: str = raw_data.link_type
    created_by_id: Union[int, float] = raw_data.created_by_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.IssueLinks)
    query = query.filter(and_(models.IssueLinks.id == id))
    issue_links_edited_record = query.first()

    if issue_links_edited_record:
        for key, value in {
            "id": id,
            "link_type": link_type,
            "created_at_dt": created_at_dt,
            "created_by_id": created_by_id,
            "source_issue_id": source_issue_id,
            "target_issue_id": target_issue_id,
        }.items():
            setattr(issue_links_edited_record, key, value)

        db.commit()

        db.refresh(issue_links_edited_record)

        issue_links_edited_record = (
            issue_links_edited_record.to_dict()
            if hasattr(issue_links_edited_record, "to_dict")
            else vars(issue_links_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issue_links_edited_record": issue_links_edited_record},
    }
    return res


async def delete_issue_links_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.IssueLinks)
    query = query.filter(and_(models.IssueLinks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        issue_links_deleted = record_to_delete.to_dict()
    else:
        issue_links_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issue_links_deleted": issue_links_deleted},
    }
    return res


async def get_issue_labels(
    request: Request,
    db: Session,
):

    query = db.query(models.IssueLabels)

    issue_labels_all = query.all()
    issue_labels_all = (
        [new_data.to_dict() for new_data in issue_labels_all]
        if issue_labels_all
        else issue_labels_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issue_labels_all": issue_labels_all},
    }
    return res


async def get_issue_labels_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.IssueLabels)
    query = query.filter(and_(models.IssueLabels.id == id))

    issue_labels_one = query.first()

    issue_labels_one = (
        (
            issue_labels_one.to_dict()
            if hasattr(issue_labels_one, "to_dict")
            else vars(issue_labels_one)
        )
        if issue_labels_one
        else issue_labels_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issue_labels_one": issue_labels_one},
    }
    return res


async def post_issue_labels(
    request: Request,
    db: Session,
    raw_data: schemas.PostIssueLabels,
):
    project_id: Union[int, float] = raw_data.project_id
    name: str = raw_data.name
    color: str = raw_data.color
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "color": color,
        "project_id": project_id,
        "description": description,
        "created_at_dt": created_at_dt,
    }
    new_issue_labels = models.IssueLabels(**record_to_be_added)
    db.add(new_issue_labels)
    db.commit()
    db.refresh(new_issue_labels)
    issue_labels_inserted_record = new_issue_labels.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issue_labels_inserted_record": issue_labels_inserted_record},
    }
    return res


async def put_issue_labels_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutIssueLabelsId,
):
    id: str = raw_data.id
    project_id: Union[int, float] = raw_data.project_id
    name: str = raw_data.name
    color: str = raw_data.color
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.IssueLabels)
    query = query.filter(and_(models.IssueLabels.id == id))
    issue_labels_edited_record = query.first()

    if issue_labels_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "color": color,
            "project_id": project_id,
            "description": description,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(issue_labels_edited_record, key, value)

        db.commit()

        db.refresh(issue_labels_edited_record)

        issue_labels_edited_record = (
            issue_labels_edited_record.to_dict()
            if hasattr(issue_labels_edited_record, "to_dict")
            else vars(issue_labels_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issue_labels_edited_record": issue_labels_edited_record},
    }
    return res


async def delete_issue_labels_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.IssueLabels)
    query = query.filter(and_(models.IssueLabels.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        issue_labels_deleted = record_to_delete.to_dict()
    else:
        issue_labels_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issue_labels_deleted": issue_labels_deleted},
    }
    return res


async def get_issue_attachments(
    request: Request,
    db: Session,
):

    query = db.query(models.IssueAttachments)

    issue_attachments_all = query.all()
    issue_attachments_all = (
        [new_data.to_dict() for new_data in issue_attachments_all]
        if issue_attachments_all
        else issue_attachments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issue_attachments_all": issue_attachments_all},
    }
    return res


async def get_issue_attachments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.IssueAttachments)
    query = query.filter(and_(models.IssueAttachments.id == id))

    issue_attachments_one = query.first()

    issue_attachments_one = (
        (
            issue_attachments_one.to_dict()
            if hasattr(issue_attachments_one, "to_dict")
            else vars(issue_attachments_one)
        )
        if issue_attachments_one
        else issue_attachments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issue_attachments_one": issue_attachments_one},
    }
    return res


async def post_issue_attachments(
    request: Request,
    db: Session,
    raw_data: schemas.PostIssueAttachments,
):
    issue_id: Union[int, float] = raw_data.issue_id
    uploaded_by_id: Union[int, float] = raw_data.uploaded_by_id
    file_name: str = raw_data.file_name
    file_url: str = raw_data.file_url
    file_type: str = raw_data.file_type
    file_size_bytes: Union[int, float] = raw_data.file_size_bytes
    annotation_data: str = raw_data.annotation_data
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "file_url": file_url,
        "issue_id": issue_id,
        "file_name": file_name,
        "file_type": file_type,
        "created_at_dt": created_at_dt,
        "uploaded_by_id": uploaded_by_id,
        "annotation_data": annotation_data,
        "file_size_bytes": file_size_bytes,
    }
    new_issue_attachments = models.IssueAttachments(**record_to_be_added)
    db.add(new_issue_attachments)
    db.commit()
    db.refresh(new_issue_attachments)
    issue_attachments_inserted_record = new_issue_attachments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "issue_attachments_inserted_record": issue_attachments_inserted_record
        },
    }
    return res


async def put_issue_attachments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutIssueAttachmentsId,
):
    id: str = raw_data.id
    issue_id: Union[int, float] = raw_data.issue_id
    uploaded_by_id: Union[int, float] = raw_data.uploaded_by_id
    file_name: str = raw_data.file_name
    file_url: str = raw_data.file_url
    file_type: str = raw_data.file_type
    file_size_bytes: Union[int, float] = raw_data.file_size_bytes
    annotation_data: str = raw_data.annotation_data
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.IssueAttachments)
    query = query.filter(and_(models.IssueAttachments.id == id))
    issue_attachments_edited_record = query.first()

    if issue_attachments_edited_record:
        for key, value in {
            "id": id,
            "file_url": file_url,
            "issue_id": issue_id,
            "file_name": file_name,
            "file_type": file_type,
            "created_at_dt": created_at_dt,
            "uploaded_by_id": uploaded_by_id,
            "annotation_data": annotation_data,
            "file_size_bytes": file_size_bytes,
        }.items():
            setattr(issue_attachments_edited_record, key, value)

        db.commit()

        db.refresh(issue_attachments_edited_record)

        issue_attachments_edited_record = (
            issue_attachments_edited_record.to_dict()
            if hasattr(issue_attachments_edited_record, "to_dict")
            else vars(issue_attachments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issue_attachments_edited_record": issue_attachments_edited_record},
    }
    return res


async def get_comments(
    request: Request,
    db: Session,
):

    query = db.query(models.Comments)

    comments_all = query.all()
    comments_all = (
        [new_data.to_dict() for new_data in comments_all]
        if comments_all
        else comments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_all": comments_all},
    }
    return res


async def get_comments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))

    comments_one = query.first()

    comments_one = (
        (
            comments_one.to_dict()
            if hasattr(comments_one, "to_dict")
            else vars(comments_one)
        )
        if comments_one
        else comments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_one": comments_one},
    }
    return res


async def post_comments(
    request: Request,
    db: Session,
    raw_data: schemas.PostComments,
):
    issue_id: Union[int, float] = raw_data.issue_id
    user_id: Union[int, float] = raw_data.user_id
    parent_comment_id: Union[int, float] = raw_data.parent_comment_id
    body: str = raw_data.body
    is_edited: Union[int, float] = raw_data.is_edited
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "body": body,
        "user_id": user_id,
        "issue_id": issue_id,
        "is_edited": is_edited,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "parent_comment_id": parent_comment_id,
    }
    new_comments = models.Comments(**record_to_be_added)
    db.add(new_comments)
    db.commit()
    db.refresh(new_comments)
    comments_inserted_record = new_comments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_inserted_record": comments_inserted_record},
    }
    return res


async def put_comments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCommentsId,
):
    id: str = raw_data.id
    issue_id: Union[int, float] = raw_data.issue_id
    user_id: Union[int, float] = raw_data.user_id
    parent_comment_id: Union[int, float] = raw_data.parent_comment_id
    body: str = raw_data.body
    is_edited: Union[int, float] = raw_data.is_edited
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))
    comments_edited_record = query.first()

    if comments_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "user_id": user_id,
            "issue_id": issue_id,
            "is_edited": is_edited,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "parent_comment_id": parent_comment_id,
        }.items():
            setattr(comments_edited_record, key, value)

        db.commit()

        db.refresh(comments_edited_record)

        comments_edited_record = (
            comments_edited_record.to_dict()
            if hasattr(comments_edited_record, "to_dict")
            else vars(comments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_edited_record": comments_edited_record},
    }
    return res


async def delete_comments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        comments_deleted = record_to_delete.to_dict()
    else:
        comments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_deleted": comments_deleted},
    }
    return res


async def get_projects(
    request: Request,
    db: Session,
):

    query = db.query(models.Projects)

    projects_all = query.all()
    projects_all = (
        [new_data.to_dict() for new_data in projects_all]
        if projects_all
        else projects_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_all": projects_all},
    }
    return res


async def get_projects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Projects)
    query = query.filter(and_(models.Projects.id == id))

    projects_one = query.first()

    projects_one = (
        (
            projects_one.to_dict()
            if hasattr(projects_one, "to_dict")
            else vars(projects_one)
        )
        if projects_one
        else projects_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_one": projects_one},
    }
    return res


async def post_projects(
    request: Request,
    db: Session,
    raw_data: schemas.PostProjects,
):
    owner_id: Union[int, float] = raw_data.owner_id
    name: str = raw_data.name
    slug: str = raw_data.slug
    description: str = raw_data.description
    icon: str = raw_data.icon
    color: str = raw_data.color
    settings: str = raw_data.settings
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "icon": icon,
        "name": name,
        "slug": slug,
        "color": color,
        "owner_id": owner_id,
        "settings": settings,
        "description": description,
        "created_at_dt": created_at_dt,
    }
    new_projects = models.Projects(**record_to_be_added)
    db.add(new_projects)
    db.commit()
    db.refresh(new_projects)
    projects_inserted_record = new_projects.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_inserted_record": projects_inserted_record},
    }
    return res


async def put_projects_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProjectsId,
):
    id: str = raw_data.id
    owner_id: Union[int, float] = raw_data.owner_id
    name: str = raw_data.name
    slug: str = raw_data.slug
    description: str = raw_data.description
    icon: str = raw_data.icon
    color: str = raw_data.color
    settings: str = raw_data.settings
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Projects)
    query = query.filter(and_(models.Projects.id == id))
    projects_edited_record = query.first()

    if projects_edited_record:
        for key, value in {
            "id": id,
            "icon": icon,
            "name": name,
            "slug": slug,
            "color": color,
            "owner_id": owner_id,
            "settings": settings,
            "description": description,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(projects_edited_record, key, value)

        db.commit()

        db.refresh(projects_edited_record)

        projects_edited_record = (
            projects_edited_record.to_dict()
            if hasattr(projects_edited_record, "to_dict")
            else vars(projects_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_edited_record": projects_edited_record},
    }
    return res


async def delete_projects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Projects)
    query = query.filter(and_(models.Projects.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        projects_deleted = record_to_delete.to_dict()
    else:
        projects_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_deleted": projects_deleted},
    }
    return res


async def get_issue_history(
    request: Request,
    db: Session,
):

    query = db.query(models.IssueHistory)

    issue_history_all = query.all()
    issue_history_all = (
        [new_data.to_dict() for new_data in issue_history_all]
        if issue_history_all
        else issue_history_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issue_history_all": issue_history_all},
    }
    return res


async def get_issue_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.IssueHistory)
    query = query.filter(and_(models.IssueHistory.id == id))

    issue_history_one = query.first()

    issue_history_one = (
        (
            issue_history_one.to_dict()
            if hasattr(issue_history_one, "to_dict")
            else vars(issue_history_one)
        )
        if issue_history_one
        else issue_history_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issue_history_one": issue_history_one},
    }
    return res


async def post_issue_history(
    request: Request,
    db: Session,
    raw_data: schemas.PostIssueHistory,
):
    issue_id: Union[int, float] = raw_data.issue_id
    changed_by_id: Union[int, float] = raw_data.changed_by_id
    field_name: str = raw_data.field_name
    old_value: str = raw_data.old_value
    new_value: str = raw_data.new_value
    change_note: str = raw_data.change_note
    changed_at_dt: str = convert_to_datetime(raw_data.changed_at_dt)

    record_to_be_added = {
        "issue_id": issue_id,
        "new_value": new_value,
        "old_value": old_value,
        "field_name": field_name,
        "change_note": change_note,
        "changed_at_dt": changed_at_dt,
        "changed_by_id": changed_by_id,
    }
    new_issue_history = models.IssueHistory(**record_to_be_added)
    db.add(new_issue_history)
    db.commit()
    db.refresh(new_issue_history)
    issue_history_inserted_record = new_issue_history.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issue_history_inserted_record": issue_history_inserted_record},
    }
    return res


async def put_issue_history_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutIssueHistoryId,
):
    id: str = raw_data.id
    issue_id: Union[int, float] = raw_data.issue_id
    changed_by_id: Union[int, float] = raw_data.changed_by_id
    field_name: str = raw_data.field_name
    old_value: str = raw_data.old_value
    new_value: str = raw_data.new_value
    change_note: str = raw_data.change_note
    changed_at_dt: str = convert_to_datetime(raw_data.changed_at_dt)

    query = db.query(models.IssueHistory)
    query = query.filter(and_(models.IssueHistory.id == id))
    issue_history_edited_record = query.first()

    if issue_history_edited_record:
        for key, value in {
            "id": id,
            "issue_id": issue_id,
            "new_value": new_value,
            "old_value": old_value,
            "field_name": field_name,
            "change_note": change_note,
            "changed_at_dt": changed_at_dt,
            "changed_by_id": changed_by_id,
        }.items():
            setattr(issue_history_edited_record, key, value)

        db.commit()

        db.refresh(issue_history_edited_record)

        issue_history_edited_record = (
            issue_history_edited_record.to_dict()
            if hasattr(issue_history_edited_record, "to_dict")
            else vars(issue_history_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issue_history_edited_record": issue_history_edited_record},
    }
    return res


async def delete_issue_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.IssueHistory)
    query = query.filter(and_(models.IssueHistory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        issue_history_deleted = record_to_delete.to_dict()
    else:
        issue_history_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issue_history_deleted": issue_history_deleted},
    }
    return res


async def delete_ai_analysis_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AiAnalysisLogs)
    query = query.filter(and_(models.AiAnalysisLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ai_analysis_logs_deleted = record_to_delete.to_dict()
    else:
        ai_analysis_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_analysis_logs_deleted": ai_analysis_logs_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_notification_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notification_preferences_deleted = record_to_delete.to_dict()
    else:
        notification_preferences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_deleted": notification_preferences_deleted},
    }
    return res


async def delete_issue_attachments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.IssueAttachments)
    query = query.filter(and_(models.IssueAttachments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        issue_attachments_deleted = record_to_delete.to_dict()
    else:
        issue_attachments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"issue_attachments_deleted": issue_attachments_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """Jncl9ADIEXjcJCDnRY0ZOhOc6b7DRWaaFx0YzyzvpqA="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_webhooks(
    request: Request,
    db: Session,
):

    query = db.query(models.Webhooks)

    webhooks_all = query.all()
    webhooks_all = (
        [new_data.to_dict() for new_data in webhooks_all]
        if webhooks_all
        else webhooks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"webhooks_all": webhooks_all},
    }
    return res


async def get_webhooks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Webhooks)
    query = query.filter(and_(models.Webhooks.id == id))

    webhooks_one = query.first()

    webhooks_one = (
        (
            webhooks_one.to_dict()
            if hasattr(webhooks_one, "to_dict")
            else vars(webhooks_one)
        )
        if webhooks_one
        else webhooks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"webhooks_one": webhooks_one},
    }
    return res


async def post_webhooks(
    request: Request,
    db: Session,
    raw_data: schemas.PostWebhooks,
):
    project_id: Union[int, float] = raw_data.project_id
    created_by_id: Union[int, float] = raw_data.created_by_id
    name: str = raw_data.name
    url: str = raw_data.url
    secret_token: str = raw_data.secret_token
    events: str = raw_data.events
    is_active: Union[int, float] = raw_data.is_active
    last_triggered_at_dt: str = convert_to_datetime(raw_data.last_triggered_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "url": url,
        "name": name,
        "events": events,
        "is_active": is_active,
        "project_id": project_id,
        "secret_token": secret_token,
        "created_at_dt": created_at_dt,
        "created_by_id": created_by_id,
        "last_triggered_at_dt": last_triggered_at_dt,
    }
    new_webhooks = models.Webhooks(**record_to_be_added)
    db.add(new_webhooks)
    db.commit()
    db.refresh(new_webhooks)
    webhooks_inserted_record = new_webhooks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"webhooks_inserted_record": webhooks_inserted_record},
    }
    return res


async def put_webhooks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWebhooksId,
):
    id: str = raw_data.id
    project_id: Union[int, float] = raw_data.project_id
    created_by_id: Union[int, float] = raw_data.created_by_id
    name: str = raw_data.name
    url: str = raw_data.url
    secret_token: str = raw_data.secret_token
    events: str = raw_data.events
    is_active: Union[int, float] = raw_data.is_active
    last_triggered_at_dt: str = convert_to_datetime(raw_data.last_triggered_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Webhooks)
    query = query.filter(and_(models.Webhooks.id == id))
    webhooks_edited_record = query.first()

    if webhooks_edited_record:
        for key, value in {
            "id": id,
            "url": url,
            "name": name,
            "events": events,
            "is_active": is_active,
            "project_id": project_id,
            "secret_token": secret_token,
            "created_at_dt": created_at_dt,
            "created_by_id": created_by_id,
            "last_triggered_at_dt": last_triggered_at_dt,
        }.items():
            setattr(webhooks_edited_record, key, value)

        db.commit()

        db.refresh(webhooks_edited_record)

        webhooks_edited_record = (
            webhooks_edited_record.to_dict()
            if hasattr(webhooks_edited_record, "to_dict")
            else vars(webhooks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"webhooks_edited_record": webhooks_edited_record},
    }
    return res


async def delete_webhooks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Webhooks)
    query = query.filter(and_(models.Webhooks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        webhooks_deleted = record_to_delete.to_dict()
    else:
        webhooks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"webhooks_deleted": webhooks_deleted},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """Jncl9ADIEXjcJCDnRY0ZOhOc6b7DRWaaFx0YzyzvpqA=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """Jncl9ADIEXjcJCDnRY0ZOhOc6b7DRWaaFx0YzyzvpqA="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
