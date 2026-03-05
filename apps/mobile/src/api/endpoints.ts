import { api } from './client';
import {
  AuthTokens,
  DashboardHome,
  NonConformity,
  NonConformityList,
  RunCreateResponse,
  RunItemInput,
  RunRecord,
  TemplateDetail,
  TemplateSummary,
  UserMe,
} from '../types/api';

export const authApi = {
  login: async (email: string, password: string): Promise<AuthTokens> => {
    const { data } = await api.post<AuthTokens>('/auth/login', { email, password });
    return data;
  },
  refresh: async (refresh_token: string): Promise<AuthTokens> => {
    const { data } = await api.post<AuthTokens>('/auth/refresh', { refresh_token });
    return data;
  },
  me: async (): Promise<UserMe> => {
    const { data } = await api.get<UserMe>('/auth/me');
    return data;
  },
};

export const dashboardApi = {
  home: async (): Promise<DashboardHome> => {
    const { data } = await api.get<DashboardHome>('/dashboard/home');
    return data;
  },
};

export const templatesApi = {
  list: async (): Promise<TemplateSummary[]> => {
    const { data } = await api.get<TemplateSummary[]>('/templates');
    return data;
  },
  get: async (id: number): Promise<TemplateDetail> => {
    const { data } = await api.get<TemplateDetail>(`/templates/${id}`);
    return data;
  },
};

export const runsApi = {
  list: async (): Promise<RunRecord[]> => {
    const { data } = await api.get<RunRecord[]>('/runs');
    return data;
  },
  create: async (params: {
    template_id: number;
    run_date: string;
    shift?: 'manha' | 'tarde' | 'madrugada' | null;
    corrective_action_summary?: string;
    items: RunItemInput[];
  }): Promise<RunCreateResponse> => {
    const { data } = await api.post<RunCreateResponse>('/runs', params);
    return data;
  },
};

export const nonconformitiesApi = {
  list: async (): Promise<NonConformity[]> => {
    const { data } = await api.get<NonConformityList>('/nonconformities');
    return data.items;
  },
  detail: async (id: number): Promise<NonConformity> => {
    const { data } = await api.get<NonConformity>(`/nonconformities/${id}`);
    return data;
  },
  close: async (id: number, closure_note?: string): Promise<NonConformity> => {
    const { data } = await api.post<NonConformity>(`/nonconformities/${id}/close`, {
      closure_note,
    });
    return data;
  },
};

export const attachmentsApi = {
  upload: async (params: { uri: string; fileName: string; mimeType?: string; runId?: number; nonconformityId?: number }) => {
    const form = new FormData();
    form.append('file', {
      uri: params.uri,
      type: params.mimeType ?? 'image/jpeg',
      name: params.fileName,
    } as any);

    if (params.runId) {
      form.append('run_id', String(params.runId));
    }
    if (params.nonconformityId) {
      form.append('nonconformity_id', String(params.nonconformityId));
    }

    const { data } = await api.post('/attachments/upload', form, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return data;
  },
};
