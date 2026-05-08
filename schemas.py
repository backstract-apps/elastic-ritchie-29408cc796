from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AiAnalysisLogs(BaseModel):
    issue_id: int
    triggered_by_id: int
    analysis_type: str
    input_snapshot: Optional[str]=None
    result_payload: Optional[str]=None
    confidence_score: Optional[float]=None
    model_version: Optional[str]=None
    processing_ms: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadAiAnalysisLogs(BaseModel):
    issue_id: int
    triggered_by_id: int
    analysis_type: str
    input_snapshot: Optional[str]=None
    result_payload: Optional[str]=None
    confidence_score: Optional[float]=None
    model_version: Optional[str]=None
    processing_ms: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Comments(BaseModel):
    issue_id: int
    user_id: int
    parent_comment_id: Optional[Union[int, float]]=None
    body: str
    is_edited: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadComments(BaseModel):
    issue_id: int
    user_id: int
    parent_comment_id: Optional[Union[int, float]]=None
    body: str
    is_edited: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class IssueAttachments(BaseModel):
    issue_id: int
    uploaded_by_id: int
    file_name: str
    file_url: str
    file_type: Optional[str]=None
    file_size_bytes: Optional[Union[int, float]]=None
    annotation_data: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadIssueAttachments(BaseModel):
    issue_id: int
    uploaded_by_id: int
    file_name: str
    file_url: str
    file_type: Optional[str]=None
    file_size_bytes: Optional[Union[int, float]]=None
    annotation_data: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class IssueHistory(BaseModel):
    issue_id: int
    changed_by_id: int
    field_name: str
    old_value: Optional[str]=None
    new_value: Optional[str]=None
    change_note: Optional[str]=None
    changed_at_dt: Optional[Any]=None


class ReadIssueHistory(BaseModel):
    issue_id: int
    changed_by_id: int
    field_name: str
    old_value: Optional[str]=None
    new_value: Optional[str]=None
    change_note: Optional[str]=None
    changed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class IssueLabelAssignments(BaseModel):
    issue_id: int
    label_id: int
    assigned_at_dt: Optional[Any]=None


class ReadIssueLabelAssignments(BaseModel):
    issue_id: int
    label_id: int
    assigned_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class IssueLabels(BaseModel):
    project_id: int
    name: str
    color: str
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadIssueLabels(BaseModel):
    project_id: int
    name: str
    color: str
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class IssueLinks(BaseModel):
    source_issue_id: int
    target_issue_id: int
    link_type: str
    created_by_id: int
    created_at_dt: Optional[Any]=None


class ReadIssueLinks(BaseModel):
    source_issue_id: int
    target_issue_id: int
    link_type: str
    created_by_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Issues(BaseModel):
    project_id: int
    sprint_id: Optional[Union[int, float]]=None
    reporter_id: int
    assignee_id: Optional[Union[int, float]]=None
    bug_code: str
    title: str
    description: Optional[str]=None
    status: str
    severity: str
    priority: str
    issue_type: str
    story_points: Optional[Union[int, float]]=None
    ai_analysis: Optional[str]=None
    sla_breach_at_dt: Optional[Any]=None
    due_date_dt: Optional[Any]=None
    resolved_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadIssues(BaseModel):
    project_id: int
    sprint_id: Optional[Union[int, float]]=None
    reporter_id: int
    assignee_id: Optional[Union[int, float]]=None
    bug_code: str
    title: str
    description: Optional[str]=None
    status: str
    severity: str
    priority: str
    issue_type: str
    story_points: Optional[Union[int, float]]=None
    ai_analysis: Optional[str]=None
    sla_breach_at_dt: Optional[Any]=None
    due_date_dt: Optional[Any]=None
    resolved_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NotificationPreferences(BaseModel):
    user_id: int
    preferences: str
    updated_at_dt: Optional[Any]=None


class ReadNotificationPreferences(BaseModel):
    user_id: int
    preferences: str
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    recipient_id: int
    actor_id: Optional[Union[int, float]]=None
    issue_id: Optional[Union[int, float]]=None
    notification_type: str
    title: str
    body: Optional[str]=None
    is_read: int
    delivery_channel: str
    created_at_dt: Optional[Any]=None
    read_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    recipient_id: int
    actor_id: Optional[Union[int, float]]=None
    issue_id: Optional[Union[int, float]]=None
    notification_type: str
    title: str
    body: Optional[str]=None
    is_read: int
    delivery_channel: str
    created_at_dt: Optional[Any]=None
    read_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PresenceSessions(BaseModel):
    user_id: int
    issue_id: int
    session_token: str
    last_seen_at_dt: Any
    started_at_dt: Optional[Any]=None


class ReadPresenceSessions(BaseModel):
    user_id: int
    issue_id: int
    session_token: str
    last_seen_at_dt: Any
    started_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProjectMembers(BaseModel):
    project_id: int
    user_id: int
    role: str
    joined_at_dt: Optional[Any]=None


class ReadProjectMembers(BaseModel):
    project_id: int
    user_id: int
    role: str
    joined_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Projects(BaseModel):
    owner_id: int
    name: str
    slug: str
    description: Optional[str]=None
    icon: Optional[str]=None
    color: Optional[str]=None
    settings: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadProjects(BaseModel):
    owner_id: int
    name: str
    slug: str
    description: Optional[str]=None
    icon: Optional[str]=None
    color: Optional[str]=None
    settings: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SavedFilters(BaseModel):
    user_id: int
    project_id: Optional[Union[int, float]]=None
    name: str
    filter_config: str
    is_shared: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSavedFilters(BaseModel):
    user_id: int
    project_id: Optional[Union[int, float]]=None
    name: str
    filter_config: str
    is_shared: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SprintVelocitySnapshots(BaseModel):
    sprint_id: int
    snapshot_date: str
    total_points: int
    completed_points: int
    remaining_points: int
    open_issue_count: int
    closed_issue_count: int
    created_at_dt: Optional[Any]=None


class ReadSprintVelocitySnapshots(BaseModel):
    sprint_id: int
    snapshot_date: str
    total_points: int
    completed_points: int
    remaining_points: int
    open_issue_count: int
    closed_issue_count: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Sprints(BaseModel):
    project_id: int
    name: str
    status: str
    goal: Optional[str]=None
    velocity_points: Optional[Union[int, float]]=None
    ai_health_summary: Optional[str]=None
    start_date_dt: Optional[Any]=None
    end_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadSprints(BaseModel):
    project_id: int
    name: str
    status: str
    goal: Optional[str]=None
    velocity_points: Optional[Union[int, float]]=None
    ai_health_summary: Optional[str]=None
    start_date_dt: Optional[Any]=None
    end_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Webhooks(BaseModel):
    project_id: int
    created_by_id: int
    name: str
    url: str
    secret_token: Optional[str]=None
    events: str
    is_active: int
    last_triggered_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadWebhooks(BaseModel):
    project_id: int
    created_by_id: int
    name: str
    url: str
    secret_token: Optional[str]=None
    events: str
    is_active: int
    last_triggered_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostSprints(BaseModel):
    project_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    goal: Optional[str]=None
    velocity_points: Optional[Union[int, float]]=None
    ai_health_summary: Optional[str]=None
    start_date_dt: Optional[str]=None
    end_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSprintsId(BaseModel):
    id: str = Field(..., max_length=100)
    project_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    goal: Optional[str]=None
    velocity_points: Optional[Union[int, float]]=None
    ai_health_summary: Optional[str]=None
    start_date_dt: Optional[str]=None
    end_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSprintVelocitySnapshots(BaseModel):
    sprint_id: Union[int, float] = Field(...)
    snapshot_date: str = Field(..., max_length=100)
    total_points: Union[int, float] = Field(...)
    completed_points: Union[int, float] = Field(...)
    remaining_points: Union[int, float] = Field(...)
    open_issue_count: Union[int, float] = Field(...)
    closed_issue_count: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSavedFilters(BaseModel):
    user_id: Union[int, float] = Field(...)
    project_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=100)
    filter_config: str = Field(..., max_length=100)
    is_shared: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProjectMembers(BaseModel):
    project_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    role: str = Field(..., max_length=30)
    joined_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProjectMembersId(BaseModel):
    id: str = Field(..., max_length=100)
    project_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    role: str = Field(..., max_length=30)
    joined_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSavedFiltersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    project_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=100)
    filter_config: str = Field(..., max_length=100)
    is_shared: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostIssues(BaseModel):
    project_id: Union[int, float] = Field(...)
    sprint_id: Optional[Union[int, float]]=None
    reporter_id: Union[int, float] = Field(...)
    assignee_id: Optional[Union[int, float]]=None
    bug_code: str = Field(..., max_length=20)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    status: str = Field(..., max_length=30)
    severity: str = Field(..., max_length=20)
    priority: str = Field(..., max_length=20)
    issue_type: str = Field(..., max_length=20)
    story_points: Optional[Union[int, float]]=None
    ai_analysis: Optional[str]=None
    sla_breach_at_dt: Optional[str]=None
    due_date_dt: Optional[str]=None
    resolved_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutIssuesId(BaseModel):
    id: str = Field(..., max_length=100)
    project_id: Union[int, float] = Field(...)
    sprint_id: Optional[Union[int, float]]=None
    reporter_id: Union[int, float] = Field(...)
    assignee_id: Optional[Union[int, float]]=None
    bug_code: str = Field(..., max_length=20)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    status: str = Field(..., max_length=30)
    severity: str = Field(..., max_length=20)
    priority: str = Field(..., max_length=20)
    issue_type: str = Field(..., max_length=20)
    story_points: Optional[Union[int, float]]=None
    ai_analysis: Optional[str]=None
    sla_breach_at_dt: Optional[str]=None
    due_date_dt: Optional[str]=None
    resolved_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    recipient_id: Union[int, float] = Field(...)
    actor_id: Optional[Union[int, float]]=None
    issue_id: Optional[Union[int, float]]=None
    notification_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=255)
    body: Optional[str]=None
    is_read: Union[int, float] = Field(...)
    delivery_channel: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    read_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    recipient_id: Union[int, float] = Field(...)
    actor_id: Optional[Union[int, float]]=None
    issue_id: Optional[Union[int, float]]=None
    notification_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=255)
    body: Optional[str]=None
    is_read: Union[int, float] = Field(...)
    delivery_channel: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    read_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPresenceSessions(BaseModel):
    user_id: Union[int, float] = Field(...)
    issue_id: Union[int, float] = Field(...)
    session_token: str = Field(..., max_length=255)
    last_seen_at_dt: str = Field(..., max_length=100)
    started_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPresenceSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    issue_id: Union[int, float] = Field(...)
    session_token: str = Field(..., max_length=255)
    last_seen_at_dt: str = Field(..., max_length=100)
    started_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostIssueLabelAssignments(BaseModel):
    issue_id: Union[int, float] = Field(...)
    label_id: Union[int, float] = Field(...)
    assigned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutIssueLabelAssignmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    issue_id: Union[int, float] = Field(...)
    label_id: Union[int, float] = Field(...)
    assigned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSprintVelocitySnapshotsId(BaseModel):
    id: str = Field(..., max_length=100)
    sprint_id: Union[int, float] = Field(...)
    snapshot_date: str = Field(..., max_length=100)
    total_points: Union[int, float] = Field(...)
    completed_points: Union[int, float] = Field(...)
    remaining_points: Union[int, float] = Field(...)
    open_issue_count: Union[int, float] = Field(...)
    closed_issue_count: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAiAnalysisLogs(BaseModel):
    issue_id: Union[int, float] = Field(...)
    triggered_by_id: Union[int, float] = Field(...)
    analysis_type: str = Field(..., max_length=50)
    input_snapshot: Optional[str]=None
    result_payload: Optional[str]=None
    confidence_score: Optional[Any]=None
    model_version: Optional[str]=None
    processing_ms: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAiAnalysisLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    issue_id: Union[int, float] = Field(...)
    triggered_by_id: Union[int, float] = Field(...)
    analysis_type: str = Field(..., max_length=50)
    input_snapshot: Optional[str]=None
    result_payload: Optional[str]=None
    confidence_score: Optional[Any]=None
    model_version: Optional[str]=None
    processing_ms: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotificationPreferences(BaseModel):
    user_id: Union[int, float] = Field(...)
    preferences: str = Field(..., max_length=100)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationPreferencesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    preferences: str = Field(..., max_length=100)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostIssueLinks(BaseModel):
    source_issue_id: Union[int, float] = Field(...)
    target_issue_id: Union[int, float] = Field(...)
    link_type: str = Field(..., max_length=30)
    created_by_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutIssueLinksId(BaseModel):
    id: str = Field(..., max_length=100)
    source_issue_id: Union[int, float] = Field(...)
    target_issue_id: Union[int, float] = Field(...)
    link_type: str = Field(..., max_length=30)
    created_by_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostIssueLabels(BaseModel):
    project_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=50)
    color: str = Field(..., max_length=20)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutIssueLabelsId(BaseModel):
    id: str = Field(..., max_length=100)
    project_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=50)
    color: str = Field(..., max_length=20)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostIssueAttachments(BaseModel):
    issue_id: Union[int, float] = Field(...)
    uploaded_by_id: Union[int, float] = Field(...)
    file_name: str = Field(..., max_length=255)
    file_url: str = Field(..., max_length=100)
    file_type: Optional[str]=None
    file_size_bytes: Optional[Union[int, float]]=None
    annotation_data: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutIssueAttachmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    issue_id: Union[int, float] = Field(...)
    uploaded_by_id: Union[int, float] = Field(...)
    file_name: str = Field(..., max_length=255)
    file_url: str = Field(..., max_length=100)
    file_type: Optional[str]=None
    file_size_bytes: Optional[Union[int, float]]=None
    annotation_data: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostComments(BaseModel):
    issue_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    parent_comment_id: Optional[Union[int, float]]=None
    body: str = Field(..., max_length=100)
    is_edited: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCommentsId(BaseModel):
    id: str = Field(..., max_length=100)
    issue_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    parent_comment_id: Optional[Union[int, float]]=None
    body: str = Field(..., max_length=100)
    is_edited: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProjects(BaseModel):
    owner_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    description: Optional[str]=None
    icon: Optional[str]=None
    color: Optional[str]=None
    settings: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProjectsId(BaseModel):
    id: str = Field(..., max_length=100)
    owner_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    description: Optional[str]=None
    icon: Optional[str]=None
    color: Optional[str]=None
    settings: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostIssueHistory(BaseModel):
    issue_id: Union[int, float] = Field(...)
    changed_by_id: Union[int, float] = Field(...)
    field_name: str = Field(..., max_length=100)
    old_value: Optional[str]=None
    new_value: Optional[str]=None
    change_note: Optional[str]=None
    changed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutIssueHistoryId(BaseModel):
    id: str = Field(..., max_length=100)
    issue_id: Union[int, float] = Field(...)
    changed_by_id: Union[int, float] = Field(...)
    field_name: str = Field(..., max_length=100)
    old_value: Optional[str]=None
    new_value: Optional[str]=None
    change_note: Optional[str]=None
    changed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWebhooks(BaseModel):
    project_id: Union[int, float] = Field(...)
    created_by_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    url: str = Field(..., max_length=100)
    secret_token: Optional[str]=None
    events: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)
    last_triggered_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWebhooksId(BaseModel):
    id: str = Field(..., max_length=100)
    project_id: Union[int, float] = Field(...)
    created_by_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    url: str = Field(..., max_length=100)
    secret_token: Optional[str]=None
    events: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)
    last_triggered_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetSprintsIdQueryParams(BaseModel):
    """Query parameter validation for get_sprints_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSprintVelocitySnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for get_sprint_velocity_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSavedFiltersIdQueryParams(BaseModel):
    """Query parameter validation for get_saved_filters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetIssueLabelAssignmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_issue_label_assignments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSprintsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sprints_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProjectMembersIdQueryParams(BaseModel):
    """Query parameter validation for get_project_members_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProjectMembersIdQueryParams(BaseModel):
    """Query parameter validation for delete_project_members_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSavedFiltersIdQueryParams(BaseModel):
    """Query parameter validation for delete_saved_filters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetIssuesIdQueryParams(BaseModel):
    """Query parameter validation for get_issues_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteIssuesIdQueryParams(BaseModel):
    """Query parameter validation for delete_issues_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPresenceSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_presence_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePresenceSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_presence_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteIssueLabelAssignmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_issue_label_assignments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSprintVelocitySnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sprint_velocity_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAiAnalysisLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_ai_analysis_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for get_notification_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetIssueLinksIdQueryParams(BaseModel):
    """Query parameter validation for get_issue_links_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteIssueLinksIdQueryParams(BaseModel):
    """Query parameter validation for delete_issue_links_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetIssueLabelsIdQueryParams(BaseModel):
    """Query parameter validation for get_issue_labels_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteIssueLabelsIdQueryParams(BaseModel):
    """Query parameter validation for delete_issue_labels_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetIssueAttachmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_issue_attachments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCommentsIdQueryParams(BaseModel):
    """Query parameter validation for get_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCommentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProjectsIdQueryParams(BaseModel):
    """Query parameter validation for get_projects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProjectsIdQueryParams(BaseModel):
    """Query parameter validation for delete_projects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetIssueHistoryIdQueryParams(BaseModel):
    """Query parameter validation for get_issue_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteIssueHistoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_issue_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAiAnalysisLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_ai_analysis_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_notification_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteIssueAttachmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_issue_attachments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWebhooksIdQueryParams(BaseModel):
    """Query parameter validation for get_webhooks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWebhooksIdQueryParams(BaseModel):
    """Query parameter validation for delete_webhooks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
