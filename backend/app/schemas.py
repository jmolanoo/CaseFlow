import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


# --- Auth Schemas ---
class UserCreate(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=100)
    password: str = Field(..., min_length=6)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    auth_provider: str = "local"
    is_verified: bool = True
    created_at: datetime.datetime

    model_config = ConfigDict(from_attributes=True)


class AuthProvidersResponse(BaseModel):
    google_enabled: bool
    google_client_id: str = ""


class GoogleLoginRequest(BaseModel):
    credential: str = Field(..., min_length=10)


class OTPStartResponse(BaseModel):
    masked_email: str
    message: str
    expires_in_minutes: int = 10
    dev_code: Optional[str] = None


class RegisterStartRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=100)


class RegisterResendRequest(BaseModel):
    email: EmailStr


class ValidateOTPRequest(BaseModel):
    email: EmailStr
    code: str = Field(..., min_length=6, max_length=6)


class CompleteRegistrationRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=100)
    code: str = Field(..., min_length=6, max_length=6)
    password: str = Field(..., min_length=6)
    confirm_password: str = Field(..., min_length=6)


class ForgotPasswordStartRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    email: EmailStr
    code: str = Field(..., min_length=6, max_length=6)
    new_password: str = Field(..., min_length=6)
    confirm_password: str = Field(..., min_length=6)


class ChangePasswordCompleteRequest(BaseModel):
    code: str = Field(..., min_length=6, max_length=6)
    new_password: str = Field(..., min_length=6)
    confirm_password: str = Field(..., min_length=6)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class TokenPayload(BaseModel):
    sub: Optional[str] = None
    exp: Optional[int] = None


# --- AI Vault Schemas ---
class AIConnectRequest(BaseModel):
    provider: Optional[str] = "auto"
    api_key: str = Field(..., min_length=4)
    model_name: Optional[str] = None
    desk_slug: Optional[str] = None
    base_url: Optional[str] = None


class AIDiscoverRequest(BaseModel):
    api_key: str = Field(..., min_length=4)
    provider: Optional[str] = "auto"
    base_url: Optional[str] = None


class AIUseGlobalRequest(BaseModel):
    desk_slug: str
    model_name: Optional[str] = None


class AIModelUpdateRequest(BaseModel):
    model_name: str = Field(..., min_length=1)
    desk_slug: Optional[str] = None


class ModelOption(BaseModel):
    id: str
    name: str
    description: str


class AIStatusResponse(BaseModel):
    is_connected: bool
    provider: Optional[str] = None
    provider_label: Optional[str] = None
    protocol: Optional[str] = None
    base_url: Optional[str] = None
    model_name: Optional[str] = None
    latency_ms: Optional[float] = None
    last_tested_at: Optional[datetime.datetime] = None
    available_models: List[ModelOption] = []
    desk_slug: Optional[str] = None
    desk_name: Optional[str] = None


class AITestResponse(BaseModel):
    success: bool
    latency_ms: float
    message: str
    provider: str
    provider_label: Optional[str] = None
    protocol: Optional[str] = None
    base_url: Optional[str] = None
    model_name: str
    models: List[ModelOption]


# --- Category & Priority Schemas ---
class CategoryBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    description: Optional[str] = None
    color: str = "#f43f5e"
    icon: str = "Folder"


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    description: Optional[str] = None
    color: Optional[str] = None
    icon: Optional[str] = None


class CategoryResponse(CategoryBase):
    id: int
    help_desk_id: int

    model_config = ConfigDict(from_attributes=True)


class PriorityBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    level: int = Field(..., ge=1, le=4)
    color: str = "#f43f5e"
    sla_response_hours: int = Field(..., ge=1)
    sla_resolution_hours: int = Field(..., ge=1)


class PriorityCreate(PriorityBase):
    pass


class PriorityUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    level: Optional[int] = Field(None, ge=1, le=4)
    color: Optional[str] = None
    sla_response_hours: Optional[int] = Field(None, ge=1)
    sla_resolution_hours: Optional[int] = Field(None, ge=1)


class PriorityResponse(PriorityBase):
    id: int
    help_desk_id: int

    model_config = ConfigDict(from_attributes=True)


# --- HelpDesk Schemas ---
class HelpDeskCreateWizard(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    slug: str = Field(..., min_length=3, max_length=50, pattern="^[a-z0-9-]+$")
    description: Optional[str] = None
    enable_ai: bool = False
    use_global_ai_key: bool = False
    categories: List[CategoryCreate] = []
    priorities: List[PriorityCreate] = []
    invite_emails: List[EmailStr] = []


class HelpDeskUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=3, max_length=100)
    description: Optional[str] = None


class HelpDeskResponse(BaseModel):
    id: int
    name: str
    slug: str
    description: Optional[str]
    is_ai_enabled: bool
    is_ai_active: bool = False
    created_at: datetime.datetime
    categories: List[CategoryResponse] = []
    priorities: List[PriorityResponse] = []
    user_role: Optional[str] = "admin"
    is_owner: bool = False

    model_config = ConfigDict(from_attributes=True)


class HelpDeskListItem(BaseModel):
    id: int
    name: str
    slug: str
    description: Optional[str]
    is_ai_enabled: bool
    is_ai_active: bool = False
    role: str
    members_count: int
    tickets_count: int
    sla_compliance_rate: float
    created_at: datetime.datetime


# --- Metrics Schemas ---
class DailyMetricPoint(BaseModel):
    date: str
    day: str
    received: int
    resolved: int


class OverviewMetricsResponse(BaseModel):
    total_desks: int
    total_tickets: int
    open_tickets: int
    resolved_tickets: int
    sla_compliance_rate: float
    avg_csat: Optional[float] = None
    weekly_trend: List[DailyMetricPoint]


class DeskMetricsResponse(BaseModel):
    total_tickets: int
    open_count: int
    in_progress_count: int
    waiting_count: int
    resolved_count: int
    closed_count: int
    unassigned_priority_count: int
    sla_compliance_rate: float
    avg_first_response_hours: Optional[float] = None
    avg_csat: Optional[float] = None
    weekly_trend: List[DailyMetricPoint]


# --- Ticket Schemas ---
class TicketCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    description: str = Field(..., min_length=5)
    category_id: Optional[int] = None
    priority_id: Optional[int] = None


class TicketPriorityUpdate(BaseModel):
    priority_id: int


class TicketStatusUpdate(BaseModel):
    status: str = Field(..., pattern="^(open|in_progress|waiting|resolved|closed)$")
    diagnostic: Optional[str] = None


class TicketCommentCreate(BaseModel):
    message: str = Field(..., min_length=1)
    is_internal: bool = False


class TicketCommentResponse(BaseModel):
    id: int
    ticket_id: int
    user_id: int
    user_name: str
    message: str
    is_internal: bool
    created_at: datetime.datetime

    model_config = ConfigDict(from_attributes=True)


class TicketAttachmentResponse(BaseModel):
    id: int
    ticket_id: int
    user_id: int
    user_name: str
    filename: str
    content_type: str
    size_bytes: int
    created_at: datetime.datetime

    model_config = ConfigDict(from_attributes=True)


class TicketCSATCreate(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = Field(None, max_length=1000)


class TicketResponse(BaseModel):
    id: int
    help_desk_id: int
    ticket_code: str
    title: str
    description: str
    status: str
    category_id: Optional[int]
    category_name: Optional[str]
    priority_id: Optional[int]
    priority_name: Optional[str]
    priority_level: Optional[int]
    priority_color: Optional[str] = None
    requester_id: int
    requester_name: str
    assignee_id: Optional[int]
    assignee_name: Optional[str]
    created_at: datetime.datetime
    updated_at: Optional[datetime.datetime] = None
    first_response_at: Optional[datetime.datetime] = None
    resolved_at: Optional[datetime.datetime]
    sla_response_hours: int = 24
    sla_resolution_hours: int = 24
    sla_response_due_at: Optional[datetime.datetime] = None
    sla_due_at: Optional[datetime.datetime] = None
    sla_status: str = "no_sla"
    comments_count: int = 0
    attachments_count: int = 0
    csat_rating: Optional[int] = None
    csat_comment: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class TicketDetailResponse(TicketResponse):
    comments: List[TicketCommentResponse] = []
    attachments: List[TicketAttachmentResponse] = []


# --- AI Context Schemas ---
class HelpDeskContextResponse(BaseModel):
    id: int
    help_desk_id: int
    content: str
    version: int
    updated_at: datetime.datetime

    model_config = ConfigDict(from_attributes=True)


class HelpDeskContextUpdate(BaseModel):
    content: str = Field(..., min_length=10)


class RetrospectiveIngestRequest(BaseModel):
    guidelines: Optional[str] = None


class RetrospectiveIngestResponse(BaseModel):
    success: bool
    processed_tickets: int
    version: int
    message: str
    context_preview: str


class AIRefineTicketRequest(BaseModel):
    description: str = Field(..., min_length=5)


class AIRefineTicketResponse(BaseModel):
    suggested_title: str
    suggested_category_id: Optional[int] = None
    suggested_priority_id: Optional[int] = None
    analysis: str


# --- Governance & AI Copilot Schemas ---
class AIFeatureToggleItem(BaseModel):
    id: int
    help_desk_id: int
    feature_name: str
    feature_label: str
    description: str
    role_requester: bool
    role_agent: bool
    role_admin: bool
    is_enabled: bool

    model_config = ConfigDict(from_attributes=True)


class AIFeatureToggleUpdate(BaseModel):
    feature_name: str
    role_requester: Optional[bool] = None
    role_agent: Optional[bool] = None
    role_admin: Optional[bool] = None
    is_enabled: Optional[bool] = None


class AIFeatureTogglesUpdateRequest(BaseModel):
    toggles: List[AIFeatureToggleUpdate]


class CopilotReplyRequest(BaseModel):
    tone: Optional[str] = Field("empathetic", pattern="^(empathetic|technical|concise)$")


class CopilotSuggestionResponse(BaseModel):
    suggested_reply: str
    explanation: str
    source: str


class CopilotDiagnosisResponse(BaseModel):
    diagnosis: str
    recommended_steps: List[str]
    similar_cases: List[str]


class CopilotSummaryResponse(BaseModel):
    summary: str
    key_points: List[str]


class TicketAssignRequest(BaseModel):
    assignee_id: Optional[int] = None


# --- Member Management & Invitation Schemas ---
class HelpDeskMemberResponse(BaseModel):
    id: int
    user_id: int
    email: EmailStr
    full_name: str
    role: str
    is_active: bool
    created_at: datetime.datetime

    model_config = ConfigDict(from_attributes=True)


class HelpDeskMemberUpdate(BaseModel):
    role: Optional[str] = Field(None, pattern="^(admin|agent|requester)$")
    is_active: Optional[bool] = None


class InvitationCreate(BaseModel):
    role: str = Field("requester", pattern="^(admin|agent|requester)$")
    label: Optional[str] = Field(None, max_length=150)
    max_uses: Optional[int] = Field(None, ge=1)
    expires_days: Optional[int] = Field(None, ge=1)


class InvitationResponse(BaseModel):
    id: int
    help_desk_id: int
    code: str
    role: str
    label: Optional[str] = None
    is_active: bool
    max_uses: Optional[int] = None
    uses_count: int
    expires_at: Optional[datetime.datetime] = None
    created_at: datetime.datetime
    invite_url: str

    model_config = ConfigDict(from_attributes=True)


class InvitationPreviewResponse(BaseModel):
    valid: bool
    code: str
    help_desk_name: str
    help_desk_slug: str
    role: str
    label: Optional[str] = None
    message: Optional[str] = None


class JoinDeskRequest(BaseModel):
    code: str = Field(..., min_length=4)


class JoinDeskResponse(BaseModel):
    message: str
    role: str
    desk: HelpDeskResponse


# --- Notifications Schemas ---
class NotificationResponse(BaseModel):
    id: int
    help_desk_id: Optional[int] = None
    desk_slug: Optional[str] = None
    ticket_code: Optional[str] = None
    type: str
    title: str
    message: str
    is_read: bool
    created_at: datetime.datetime


class NotificationsListResponse(BaseModel):
    unread_count: int
    items: List[NotificationResponse]
