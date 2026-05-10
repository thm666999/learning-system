const API_BASE = '/api';
const STUDENT_ID = 1;

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) throw new Error(`API Error: ${res.status}`);
  return res.json();
}

export const api = {
  // Profile
  chatBuildProfile: (message: string, history: { role: string; content: string }[]) =>
    request<{ reply: string; profile?: Record<string, string>; profile_updated: boolean }>(
      '/chat/build_profile',
      {
        method: 'POST',
        body: JSON.stringify({ student_id: STUDENT_ID, message, session_history: history }),
      }
    ),

  getProfile: () =>
    request<{ profile: Record<string, string>; updated_at: string | null }>(`/profile/${STUDENT_ID}`),

  // Resources
  generateResources: (subject: string, resource_types: string[]) =>
    request<{ task_id: string; status: string }>('/agents/generate', {
      method: 'POST',
      body: JSON.stringify({ student_id: STUDENT_ID, subject, resource_types }),
    }),

  getTaskStatus: (taskId: string) =>
    request<{ task_id: string; status: string; progress: number; resources: any[] }>(
      `/agents/task/${taskId}`
    ),

  getResources: (resourceType?: string) =>
    request<{ resources: any[] }>(
      `/resources/${STUDENT_ID}${resourceType ? `?resource_type=${resourceType}` : ''}`
    ),

  // Learning Path
  planPath: (subject: string) =>
    request<{ path_id: number; subject: string; steps: any[] }>('/path/plan', {
      method: 'POST',
      body: JSON.stringify({ student_id: STUDENT_ID, subject }),
    }),

  getPath: () =>
    request<{ id?: number; subject?: string; steps: any[] }>(`/path/${STUDENT_ID}`),

  getRecommendations: () =>
    request<{ learning_path: any; resources: any[]; profile: any }>('/push/recommend/1'),

  // Tutor
  tutorAsk: (question: string, context?: string) =>
    request<{ answer: string; image_url?: string }>('/tutor/ask', {
      method: 'POST',
      body: JSON.stringify({ student_id: STUDENT_ID, question, context }),
    }),

  // Evaluation
  getEvaluation: () =>
    request<{ report: any; student_id: number; behavior: any }>(`/evaluate/report/${STUDENT_ID}`),

  // Interaction
  recordInteraction: (actionType: string, resourceId?: number, score?: number, timeSpent?: number) =>
    request<any>('/interaction', {
      method: 'POST',
      body: JSON.stringify({
        student_id: STUDENT_ID,
        resource_id: resourceId || 0,
        action_type: actionType,
        score: score || 0,
        time_spent: timeSpent || 0,
      }),
    }),
};
