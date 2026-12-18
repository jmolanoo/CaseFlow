export type ThemeMode = 'light' | 'dark' | 'oled';

export interface AuthProvidersInfo {
  google_enabled: boolean;
  google_client_id: string;
}

export interface OTPStartResponse {
  masked_email: string;
  message: string;
  expires_in_minutes: number;
  dev_code?: string | null;
}

export interface User {
  id: number;
  email: string;
  full_name: string;
  created_at: string;
}

export interface ModelOption {
  id: string;
  name: string;
  description: string;
}

export interface AIStatus {
  is_connected: boolean;
  provider: string | null;
  provider_label?: string | null;
  protocol?: string | null;
  base_url?: string | null;
  model_name: string | null;
  latency_ms: number | null;
  last_tested_at: string | null;
  available_models: ModelOption[];
  desk_slug?: string | null;
  desk_name?: string | null;
}

export interface Category {
  id?: number;
  name: string;
  description?: string;
  color: string;
  icon: string;
}

export interface Priority {
  id?: number;
  name: string;
  level: number;
  color: string;
  sla_response_hours: number;
  sla_resolution_hours: number;
}

export interface HelpDeskListItem {
  id: number;
  name: string;
  slug: string;
  description?: string;
  is_ai_enabled: boolean;
  is_ai_active?: boolean;
  role: string;
  members_count: number;
  tickets_count: number;
  sla_compliance_rate: number;
  created_at: string;
}

export interface HelpDeskDetails {
  id: number;
  name: string;
  slug: string;
  description?: string;
  is_ai_enabled: boolean;
  is_ai_active?: boolean;
  created_at: string;
  categories: Category[];
  priorities: Priority[];
  user_role: string;
  is_owner?: boolean;
}

export interface DailyMetricPoint {
  date: string;
  day: string;
  received: number;
  resolved: number;
}

export interface OverviewMetrics {
  total_desks: number;
  total_tickets: number;
  open_tickets: number;
  resolved_tickets: number;
  sla_compliance_rate: number;
  avg_csat: number | null;
  weekly_trend: DailyMetricPoint[];
}

export interface DeskMetrics {
  total_tickets: number;
  open_count: number;
  in_progress_count: number;
  waiting_count: number;
  resolved_count: number;
  closed_count: number;
  unassigned_priority_count: number;
  sla_compliance_rate: number;
  avg_first_response_hours: number | null;
  avg_csat: number | null;
  weekly_trend: DailyMetricPoint[];
}

export interface TicketComment {
  id: number;
  ticket_id: number;
  user_id: number;
  user_name: string;
  message: string;
  is_internal: boolean;
  created_at: string;
}

export interface TicketAttachment {
  id: number;
  ticket_id: number;
  user_id: number;
  user_name: string;
  filename: string;
  content_type: string;
  size_bytes: number;
  created_at: string;
}

export interface TicketItem {
  id: number;
  help_desk_id: number;
  ticket_code: string;
  title: string;
  description: string;
  status: 'open' | 'in_progress' | 'waiting' | 'resolved' | 'closed';
  category_id: number | null;
  category_name: string;
  priority_id: number | null;
  priority_name: string;
  priority_level: number | null;
  priority_color?: string | null;
  requester_id: number;
  requester_name: string;
  assignee_id: number | null;
  assignee_name: string | null;
  created_at: string;
  updated_at?: string | null;
  first_response_at?: string | null;
  resolved_at: string | null;
  sla_response_hours: number;
  sla_resolution_hours: number;
  sla_response_due_at?: string | null;
  sla_due_at: string | null;
  sla_status: string;
  comments_count: number;
  attachments_count?: number;
  csat_rating?: number | null;
  csat_comment?: string | null;
}

export interface TicketDetail extends TicketItem {
  comments: TicketComment[];
  attachments: TicketAttachment[];
}

export interface HelpDeskContextData {
  id: number;
  help_desk_id: number;
  content: string;
  version: number;
  updated_at: string;
}

export interface RetrospectiveIngestResult {
  success: boolean;
  processed_tickets: number;
  version: number;
  message: string;
  context_preview: string;
}

export interface AIRefineResult {
  suggested_title: string;
  suggested_category_id: number | null;
  suggested_priority_id: number | null;
  analysis: string;
}

export interface AIFeatureToggle {
  id: number;
  help_desk_id: number;
  feature_name: string;
  feature_label: string;
  description: string;
  role_requester: boolean;
  role_agent: boolean;
  role_admin: boolean;
  is_enabled: boolean;
}

export interface CopilotSuggestion {
  suggested_reply: string;
  explanation: string;
  source: string;
}

export interface CopilotDiagnosis {
  diagnosis: string;
  recommended_steps: string[];
  similar_cases: string[];
}

export interface CopilotSummary {
  summary: string;
  key_points: string[];
}

export interface HelpDeskMemberItem {
  id: number;
  user_id: number;
  email: string;
  full_name: string;
  role: string;
  is_active: boolean;
  created_at: string;
}

export interface HelpDeskInvitationItem {
  id: number;
  help_desk_id: number;
  code: string;
  role: string;
  label?: string;
  is_active: boolean;
  max_uses?: number | null;
  uses_count: number;
  expires_at?: string | null;
  created_at: string;
  invite_url: string;
}

export interface InvitationPreview {
  valid: boolean;
  code: string;
  help_desk_name: string;
  help_desk_slug: string;
  role: string;
  label?: string;
  message?: string;
}

export interface JoinDeskResult {
  message: string;
  role: string;
  desk: HelpDeskDetails;
}

export interface NotificationItem {
  id: number;
  help_desk_id: number | null;
  desk_slug: string | null;
  ticket_code: string | null;
  type: string;
  title: string;
  message: string;
  is_read: boolean;
  created_at: string;
}

export interface NotificationsResponse {
  unread_count: number;
  items: NotificationItem[];
}

const API_BASE = '/api';

function getHeaders(token?: string | null, isJson = true): HeadersInit {
  const headers: Record<string, string> = {};
  if (isJson) {
    headers['Content-Type'] = 'application/json';
  }
  const activeToken = token || localStorage.getItem('caseflow_token');
  if (activeToken) {
    headers['Authorization'] = `Bearer ${activeToken}`;
  }
  return headers;
}

async function parseError(res: Response, fallback: string): Promise<Error> {
  const err = await res.json().catch(() => ({}));
  return new Error(err.detail || fallback);
}

export const api = {
  // Auth
  async getAuthProviders(): Promise<AuthProvidersInfo> {
    const res = await fetch(`${API_BASE}/auth/providers`);
    if (!res.ok) return { google_enabled: false, google_client_id: '' };
    return res.json();
  },

  async loginWithGoogle(credential: string) {
    const res = await fetch(`${API_BASE}/auth/google`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ credential }),
    });
    if (!res.ok) throw await parseError(res, 'No se pudo autenticar con Google');
    return res.json();
  },

  async startRegistration(email: string, full_name: string): Promise<OTPStartResponse> {
    const res = await fetch(`${API_BASE}/auth/register/start`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ email, full_name }),
    });
    if (!res.ok) throw await parseError(res, 'Error al iniciar registro');
    return res.json();
  },

  async resendRegistrationCode(email: string): Promise<OTPStartResponse> {
    const res = await fetch(`${API_BASE}/auth/register/resend`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ email }),
    });
    if (!res.ok) throw await parseError(res, 'Error al reenviar código');
    return res.json();
  },

  async validateRegistrationCode(email: string, code: string) {
    const res = await fetch(`${API_BASE}/auth/register/validate-code`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ email, code }),
    });
    if (!res.ok) throw await parseError(res, 'Código inválido');
    return res.json();
  },

  async completeRegistration(
    email: string,
    full_name: string,
    code: string,
    password: string,
    confirm_password: string
  ) {
    const res = await fetch(`${API_BASE}/auth/register/complete`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ email, full_name, code, password, confirm_password }),
    });
    if (!res.ok) throw await parseError(res, 'Error al completar registro');
    return res.json();
  },

  async startForgotPassword(email: string): Promise<OTPStartResponse> {
    const res = await fetch(`${API_BASE}/auth/forgot-password/start`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ email }),
    });
    if (!res.ok) throw await parseError(res, 'Error al solicitar código de recuperación');
    return res.json();
  },

  async resetPassword(email: string, code: string, new_password: string, confirm_password: string) {
    const res = await fetch(`${API_BASE}/auth/forgot-password/reset`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ email, code, new_password, confirm_password }),
    });
    if (!res.ok) throw await parseError(res, 'Error al restablecer contraseña');
    return res.json();
  },

  async startChangePassword(): Promise<OTPStartResponse> {
    const res = await fetch(`${API_BASE}/auth/change-password/start`, {
      method: 'POST',
      headers: getHeaders(),
    });
    if (!res.ok) throw await parseError(res, 'Error al enviar código de verificación');
    return res.json();
  },

  async completeChangePassword(code: string, new_password: string, confirm_password: string) {
    const res = await fetch(`${API_BASE}/auth/change-password/complete`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ code, new_password, confirm_password }),
    });
    if (!res.ok) throw await parseError(res, 'Error al actualizar contraseña');
    return res.json();
  },

  async register(email: string, full_name: string, password: string) {
    const res = await fetch(`${API_BASE}/auth/register`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ email, full_name, password }),
    });
    if (!res.ok) throw await parseError(res, 'Error al registrar usuario');
    return res.json();
  },

  async login(email: string, password: string) {
    const res = await fetch(`${API_BASE}/auth/login`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ email, password }),
    });
    if (!res.ok) throw await parseError(res, 'Credenciales inválidas');
    return res.json();
  },

  async getMe(): Promise<User> {
    const res = await fetch(`${API_BASE}/auth/me`, {
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Sesión expirada o no autorizada');
    return res.json();
  },

  // AI Vault (Universal Provider-Agnostic)
  async discoverAIKey(api_key: string, provider = 'auto', base_url?: string) {
    const res = await fetch(`${API_BASE}/ai/vault/discover`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ api_key, provider, base_url: base_url || undefined }),
    });
    if (!res.ok) throw await parseError(res, 'No se pudo detectar el proveedor de la API key');
    return res.json();
  },

  async getAIProviders(): Promise<Record<string, ModelOption[]>> {
    const res = await fetch(`${API_BASE}/ai/vault/providers`, { headers: getHeaders() });
    if (!res.ok) throw new Error('Error al consultar catálogo de modelos');
    return res.json();
  },

  async getAIStatus(): Promise<AIStatus> {
    const res = await fetch(`${API_BASE}/ai/vault/status`, {
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Error al consultar estado de IA');
    return res.json();
  },

  async testAIKey(provider: string, api_key: string, model_name?: string) {
    const res = await fetch(`${API_BASE}/ai/vault/test`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ provider, api_key, model_name }),
    });
    if (!res.ok) throw await parseError(res, 'Fallo en la prueba de conexión');
    return res.json();
  },

  async testAIConnection(provider: string, api_key: string, model_name?: string) {
    return this.testAIKey(provider, api_key, model_name);
  },

  async connectAIKey(provider: string, api_key: string, model_name?: string, base_url?: string) {
    const res = await fetch(`${API_BASE}/ai/vault/connect`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ provider, api_key, model_name, base_url: base_url || undefined }),
    });
    if (!res.ok) throw await parseError(res, 'Error al vincular clave de API');
    return res.json();
  },

  async disconnectAI() {
    const res = await fetch(`${API_BASE}/ai/vault/disconnect`, {
      method: 'DELETE',
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Error al desvincular credenciales');
    return res.json();
  },

  async getDeskAIStatus(slug: string): Promise<AIStatus> {
    const res = await fetch(`${API_BASE}/ai/vault/status?desk_slug=${encodeURIComponent(slug)}`, {
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Error al consultar estado de IA para esta mesa');
    return res.json();
  },

  async connectDeskAIKey(
    slug: string,
    provider: string,
    api_key: string,
    model_name?: string,
    base_url?: string
  ): Promise<{ success: boolean; latency_ms: number; message: string; model_name: string; provider: string; provider_label?: string }> {
    const res = await fetch(`${API_BASE}/ai/vault/connect`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ desk_slug: slug, provider, api_key, model_name, base_url: base_url || undefined }),
    });
    if (!res.ok) throw await parseError(res, 'No se pudo vincular la clave de API a esta mesa');
    return res.json();
  },

  async useGlobalAIKey(slug: string, model_name?: string) {
    const res = await fetch(`${API_BASE}/ai/vault/use-global`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ desk_slug: slug, model_name }),
    });
    if (!res.ok) throw await parseError(res, 'No se pudo asignar tu API Key Global');
    return res.json();
  },

  async getVaultLiveModels(deskSlug?: string): Promise<ModelOption[]> {
    const qs = deskSlug ? `?desk_slug=${encodeURIComponent(deskSlug)}` : '';
    const res = await fetch(`${API_BASE}/ai/vault/models${qs}`, {
      headers: getHeaders(),
    });
    if (!res.ok) throw await parseError(res, 'No se pudieron obtener los modelos en vivo');
    return res.json();
  },

  async updateVaultModel(model_name: string, desk_slug?: string): Promise<AIStatus> {
    const res = await fetch(`${API_BASE}/ai/vault/model`, {
      method: 'PATCH',
      headers: getHeaders(),
      body: JSON.stringify({ model_name, desk_slug }),
    });
    if (!res.ok) throw await parseError(res, 'No se pudo actualizar el modelo');
    return res.json();
  },

  async disconnectDeskAI(slug: string): Promise<{ message: string }> {
    const res = await fetch(`${API_BASE}/ai/vault/disconnect?desk_slug=${encodeURIComponent(slug)}`, {
      method: 'DELETE',
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Error al desvincular IA de esta mesa');
    return res.json();
  },

  // Help Desks & Metrics
  async getMyHelpDesks(): Promise<HelpDeskListItem[]> {
    const res = await fetch(`${API_BASE}/desks`, {
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Error al cargar mesas de ayuda');
    return res.json();
  },

  async getOverviewMetrics(): Promise<OverviewMetrics> {
    const res = await fetch(`${API_BASE}/desks/metrics/overview`, {
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Error al cargar métricas globales');
    return res.json();
  },

  async getDeskMetrics(slug: string): Promise<DeskMetrics> {
    const res = await fetch(`${API_BASE}/desks/${slug}/metrics`, {
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Error al cargar métricas de la mesa');
    return res.json();
  },

  async createHelpDesk(data: {
    name: string;
    slug: string;
    description?: string;
    enable_ai?: boolean;
    use_global_ai_key?: boolean;
    categories?: Partial<Category>[];
    priorities?: Partial<Priority>[];
  }): Promise<HelpDeskDetails> {
    const res = await fetch(`${API_BASE}/desks/wizard`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify(data),
    });
    if (!res.ok) throw await parseError(res, 'Error al crear la mesa de ayuda');
    return res.json();
  },

  async createHelpDeskWizard(data: {
    name: string;
    slug: string;
    description?: string;
    enable_ai?: boolean;
    use_global_ai_key?: boolean;
    categories?: Partial<Category>[];
    priorities?: Partial<Priority>[];
  }): Promise<HelpDeskDetails> {
    return this.createHelpDesk(data);
  },

  async getDeskDetails(slug: string): Promise<HelpDeskDetails> {
    const res = await fetch(`${API_BASE}/desks/${slug}`, {
      headers: getHeaders(),
    });
    if (!res.ok) throw await parseError(res, 'Error al consultar mesa de ayuda');
    return res.json();
  },

  async updateDesk(slug: string, payload: { name?: string; description?: string }): Promise<HelpDeskDetails> {
    const res = await fetch(`${API_BASE}/desks/${slug}`, {
      method: 'PATCH',
      headers: getHeaders(),
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw await parseError(res, 'Error al actualizar la mesa de ayuda');
    return res.json();
  },

  async deleteDesk(slug: string): Promise<{ message: string }> {
    const res = await fetch(`${API_BASE}/desks/${slug}`, {
      method: 'DELETE',
      headers: getHeaders(),
    });
    if (!res.ok) throw await parseError(res, 'Error al eliminar la mesa de ayuda');
    return res.json();
  },

  async toggleDeskAI(slug: string): Promise<HelpDeskDetails> {
    const res = await fetch(`${API_BASE}/desks/${slug}/ai-toggle`, {
      method: 'PATCH',
      headers: getHeaders(),
    });
    if (!res.ok) throw await parseError(res, 'Error al cambiar estado de IA');
    return res.json();
  },

  // Categories & Priorities CRUD
  async createCategory(slug: string, payload: Partial<Category>) {
    const res = await fetch(`${API_BASE}/desks/${slug}/categories`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw await parseError(res, 'Error al crear categoría');
    return res.json();
  },

  async updateCategory(slug: string, catId: number, payload: Partial<Category>) {
    const res = await fetch(`${API_BASE}/desks/${slug}/categories/${catId}`, {
      method: 'PATCH',
      headers: getHeaders(),
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw await parseError(res, 'Error al actualizar categoría');
    return res.json();
  },

  async deleteCategory(slug: string, catId: number) {
    const res = await fetch(`${API_BASE}/desks/${slug}/categories/${catId}`, {
      method: 'DELETE',
      headers: getHeaders(),
    });
    if (!res.ok) throw await parseError(res, 'Error al eliminar categoría');
    return res.json();
  },

  async createPriority(slug: string, payload: Partial<Priority>) {
    const res = await fetch(`${API_BASE}/desks/${slug}/priorities`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw await parseError(res, 'Error al crear prioridad');
    return res.json();
  },

  async updatePriority(slug: string, prioId: number, payload: Partial<Priority>) {
    const res = await fetch(`${API_BASE}/desks/${slug}/priorities/${prioId}`, {
      method: 'PATCH',
      headers: getHeaders(),
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw await parseError(res, 'Error al actualizar prioridad');
    return res.json();
  },

  async deletePriority(slug: string, prioId: number) {
    const res = await fetch(`${API_BASE}/desks/${slug}/priorities/${prioId}`, {
      method: 'DELETE',
      headers: getHeaders(),
    });
    if (!res.ok) throw await parseError(res, 'Error al eliminar prioridad');
    return res.json();
  },

  // Invitations & Joining
  async previewInvitation(code: string): Promise<InvitationPreview> {
    const res = await fetch(`${API_BASE}/desks/invitations/preview/${encodeURIComponent(code)}`);
    if (!res.ok) throw await parseError(res, 'Enlace o código de invitación inválido');
    return res.json();
  },

  async joinDesk(code: string): Promise<JoinDeskResult> {
    const res = await fetch(`${API_BASE}/desks/join`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ code }),
    });
    if (!res.ok) throw await parseError(res, 'No fue posible unirse a la mesa de ayuda');
    return res.json();
  },

  async getDeskInvitations(slug: string): Promise<HelpDeskInvitationItem[]> {
    const res = await fetch(`${API_BASE}/desks/${slug}/invitations`, {
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Error al listar enlaces de invitación');
    return res.json();
  },

  async createDeskInvitation(
    slug: string,
    payload: {
      role: string;
      label?: string;
      max_uses?: number;
      expires_days?: number;
    }
  ): Promise<HelpDeskInvitationItem> {
    const res = await fetch(`${API_BASE}/desks/${slug}/invitations`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw await parseError(res, 'Error al generar enlace de invitación');
    return res.json();
  },

  async toggleDeskInvitation(slug: string, invitationId: number): Promise<HelpDeskInvitationItem> {
    const res = await fetch(`${API_BASE}/desks/${slug}/invitations/${invitationId}/toggle`, {
      method: 'PATCH',
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Error al alternar estado del enlace');
    return res.json();
  },

  async deleteDeskInvitation(slug: string, invitationId: number): Promise<{ message: string }> {
    const res = await fetch(`${API_BASE}/desks/${slug}/invitations/${invitationId}`, {
      method: 'DELETE',
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Error al eliminar enlace de invitación');
    return res.json();
  },

  // Members Management
  async getDeskMembers(slug: string): Promise<HelpDeskMemberItem[]> {
    const res = await fetch(`${API_BASE}/desks/${slug}/members`, {
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Error al listar miembros de la mesa');
    return res.json();
  },

  async updateDeskMember(
    slug: string,
    userId: number,
    payload: { role?: string; is_active?: boolean }
  ): Promise<HelpDeskMemberItem> {
    const res = await fetch(`${API_BASE}/desks/${slug}/members/${userId}`, {
      method: 'PATCH',
      headers: getHeaders(),
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw await parseError(res, 'Error al actualizar usuario');
    return res.json();
  },

  async removeDeskMember(slug: string, userId: number): Promise<{ message: string }> {
    const res = await fetch(`${API_BASE}/desks/${slug}/members/${userId}`, {
      method: 'DELETE',
      headers: getHeaders(),
    });
    if (!res.ok) throw await parseError(res, 'Error al eliminar usuario');
    return res.json();
  },

  // Tickets
  async getTickets(
    slug: string,
    statusFilter?: string,
    catFilter?: number,
    priorityFilter?: number,
    slaFilter?: string,
    q?: string,
    assignee?: string
  ): Promise<TicketItem[]> {
    const params = new URLSearchParams();
    if (statusFilter && statusFilter !== 'all') params.append('status', statusFilter);
    if (catFilter) params.append('category_id', catFilter.toString());
    if (priorityFilter) params.append('priority_id', priorityFilter.toString());
    if (slaFilter && slaFilter !== 'all') params.append('sla_filter', slaFilter);
    if (q && q.trim()) params.append('q', q.trim());
    if (assignee && assignee !== 'all') params.append('assignee', assignee);

    const qs = params.toString() ? `?${params.toString()}` : '';
    const res = await fetch(`${API_BASE}/desks/${slug}/tickets${qs}`, {
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Error al cargar tickets');
    return res.json();
  },

  async exportTicketsCsv(
    slug: string,
    statusFilter?: string,
    catFilter?: number,
    priorityFilter?: number,
    slaFilter?: string,
    q?: string,
    assignee?: string
  ): Promise<void> {
    const params = new URLSearchParams();
    if (statusFilter && statusFilter !== 'all') params.append('status', statusFilter);
    if (catFilter) params.append('category_id', catFilter.toString());
    if (priorityFilter) params.append('priority_id', priorityFilter.toString());
    if (slaFilter && slaFilter !== 'all') params.append('sla_filter', slaFilter);
    if (q && q.trim()) params.append('q', q.trim());
    if (assignee && assignee !== 'all') params.append('assignee', assignee);

    const qs = params.toString() ? `?${params.toString()}` : '';
    const res = await fetch(`${API_BASE}/desks/${slug}/tickets/export.csv${qs}`, {
      headers: getHeaders(),
    });
    if (!res.ok) throw await parseError(res, 'Error al exportar CSV');
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `caseflow-${slug}-tickets.csv`;
    a.click();
    URL.revokeObjectURL(url);
  },

  async createTicket(
    slug: string,
    data: {
      title: string;
      description: string;
      category_id?: number | null;
      priority_id?: number | null;
    }
  ): Promise<TicketItem> {
    const res = await fetch(`${API_BASE}/desks/${slug}/tickets`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify(data),
    });
    if (!res.ok) throw await parseError(res, 'Error al crear ticket');
    return res.json();
  },

  async getTicketDetail(slug: string, ticketCode: string): Promise<TicketDetail> {
    const res = await fetch(`${API_BASE}/desks/${slug}/tickets/${ticketCode}`, {
      headers: getHeaders(),
    });
    if (!res.ok) throw await parseError(res, 'Error al consultar ticket');
    return res.json();
  },

  async updateTicketStatus(
    slug: string,
    ticketCode: string,
    statusVal: string,
    diagnostic?: string
  ): Promise<TicketItem> {
    const res = await fetch(`${API_BASE}/desks/${slug}/tickets/${ticketCode}/status`, {
      method: 'PATCH',
      headers: getHeaders(),
      body: JSON.stringify({ status: statusVal, diagnostic }),
    });
    if (!res.ok) throw await parseError(res, 'Error al actualizar estado del ticket');
    return res.json();
  },

  async updateTicketPriority(slug: string, ticketCode: string, priority_id: number): Promise<TicketItem> {
    const res = await fetch(`${API_BASE}/desks/${slug}/tickets/${ticketCode}/priority`, {
      method: 'PATCH',
      headers: getHeaders(),
      body: JSON.stringify({ priority_id }),
    });
    if (!res.ok) throw await parseError(res, 'Error al actualizar prioridad del ticket');
    return res.json();
  },

  async assignTicket(slug: string, ticketCode: string, assignee_id: number | null): Promise<TicketItem> {
    const res = await fetch(`${API_BASE}/desks/${slug}/tickets/${ticketCode}/assign`, {
      method: 'PATCH',
      headers: getHeaders(),
      body: JSON.stringify({ assignee_id }),
    });
    if (!res.ok) throw await parseError(res, 'Error al asignar ticket');
    return res.json();
  },

  async addTicketComment(
    slug: string,
    ticketCode: string,
    message: string,
    is_internal = false
  ): Promise<TicketComment> {
    const res = await fetch(`${API_BASE}/desks/${slug}/tickets/${ticketCode}/comments`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ message, is_internal }),
    });
    if (!res.ok) throw await parseError(res, 'Error al registrar comentario');
    return res.json();
  },

  async submitTicketCSAT(
    slug: string,
    ticketCode: string,
    rating: number,
    comment?: string
  ): Promise<TicketItem> {
    const res = await fetch(`${API_BASE}/desks/${slug}/tickets/${ticketCode}/csat`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ rating, comment }),
    });
    if (!res.ok) throw await parseError(res, 'Error al registrar calificación CSAT');
    return res.json();
  },

  async uploadAttachment(slug: string, ticketCode: string, file: File): Promise<TicketAttachment> {
    const formData = new FormData();
    formData.append('file', file);
    const res = await fetch(`${API_BASE}/desks/${slug}/tickets/${ticketCode}/attachments`, {
      method: 'POST',
      headers: getHeaders(undefined, false),
      body: formData,
    });
    if (!res.ok) throw await parseError(res, 'Error al subir archivo adjunto');
    return res.json();
  },

  async downloadAttachment(slug: string, ticketCode: string, attachmentId: number, filename: string): Promise<void> {
    const res = await fetch(`${API_BASE}/desks/${slug}/tickets/${ticketCode}/attachments/${attachmentId}`, {
      headers: getHeaders(undefined, false),
    });
    if (!res.ok) throw await parseError(res, 'Error al descargar adjunto');
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  },

  async deleteAttachment(slug: string, ticketCode: string, attachmentId: number): Promise<void> {
    const res = await fetch(`${API_BASE}/desks/${slug}/tickets/${ticketCode}/attachments/${attachmentId}`, {
      method: 'DELETE',
      headers: getHeaders(),
    });
    if (!res.ok) throw await parseError(res, 'Error al eliminar adjunto');
  },

  // Context & AI Retrospective
  async getDeskContext(slug: string): Promise<HelpDeskContextData> {
    const res = await fetch(`${API_BASE}/desks/${slug}/context`, {
      headers: getHeaders(),
    });
    if (!res.ok) throw await parseError(res, 'Error al consultar la memoria de soporte');
    return res.json();
  },

  async updateDeskContext(slug: string, content: string): Promise<HelpDeskContextData> {
    const res = await fetch(`${API_BASE}/desks/${slug}/context`, {
      method: 'PUT',
      headers: getHeaders(),
      body: JSON.stringify({ content }),
    });
    if (!res.ok) throw await parseError(res, 'Error al actualizar la memoria de soporte');
    return res.json();
  },

  async ingestDeskContext(slug: string, guidelines?: string): Promise<RetrospectiveIngestResult> {
    const res = await fetch(`${API_BASE}/desks/${slug}/context/ingest`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ guidelines }),
    });
    if (!res.ok) throw await parseError(res, 'Error en la síntesis de casos');
    return res.json();
  },

  async refineTicketAI(slug: string, description: string): Promise<AIRefineResult> {
    const res = await fetch(`${API_BASE}/desks/${slug}/ai/refine-ticket`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ description }),
    });
    if (!res.ok) throw await parseError(res, 'Error en el asistente de refinamiento');
    return res.json();
  },

  // Governance & AI Toggles
  async getAIToggles(slug: string): Promise<AIFeatureToggle[]> {
    const res = await fetch(`${API_BASE}/desks/${slug}/ai/toggles`, {
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Error al consultar gobierno de IA');
    return res.json();
  },

  async updateAIToggles(
    slug: string,
    toggles: {
      feature_name: string;
      role_requester?: boolean;
      role_agent?: boolean;
      role_admin?: boolean;
      is_enabled?: boolean;
    }[]
  ): Promise<AIFeatureToggle[]> {
    const res = await fetch(`${API_BASE}/desks/${slug}/ai/toggles`, {
      method: 'PUT',
      headers: getHeaders(),
      body: JSON.stringify({ toggles }),
    });
    if (!res.ok) throw await parseError(res, 'Error al actualizar gobierno de IA');
    return res.json();
  },

  // AI Copilot Endpoints
  async getCopilotSuggestedReply(
    slug: string,
    ticketCode: string,
    tone: 'empathetic' | 'technical' | 'concise' = 'empathetic'
  ): Promise<CopilotSuggestion> {
    const res = await fetch(`${API_BASE}/desks/${slug}/tickets/${ticketCode}/copilot/suggest-reply`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ tone }),
    });
    if (!res.ok) throw await parseError(res, 'Error al generar sugerencia de respuesta');
    return res.json();
  },

  async getCopilotDiagnosis(slug: string, ticketCode: string): Promise<CopilotDiagnosis> {
    const res = await fetch(`${API_BASE}/desks/${slug}/tickets/${ticketCode}/copilot/diagnose`, {
      method: 'POST',
      headers: getHeaders(),
    });
    if (!res.ok) throw await parseError(res, 'Error al obtener diagnóstico técnico');
    return res.json();
  },

  async getCopilotSummary(slug: string, ticketCode: string): Promise<CopilotSummary> {
    const res = await fetch(`${API_BASE}/desks/${slug}/tickets/${ticketCode}/copilot/summary`, {
      method: 'POST',
      headers: getHeaders(),
    });
    if (!res.ok) throw await parseError(res, 'Error al generar resumen ejecutivo');
    return res.json();
  },

  // Notifications
  async getNotifications(): Promise<NotificationsResponse> {
    const res = await fetch(`${API_BASE}/notifications`, {
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Error al cargar notificaciones');
    return res.json();
  },

  async markNotificationRead(id: number): Promise<NotificationItem> {
    const res = await fetch(`${API_BASE}/notifications/${id}/read`, {
      method: 'PATCH',
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Error al marcar notificación');
    return res.json();
  },

  async markAllNotificationsRead(): Promise<void> {
    const res = await fetch(`${API_BASE}/notifications/read-all`, {
      method: 'PATCH',
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Error al marcar notificaciones');
  },
};
