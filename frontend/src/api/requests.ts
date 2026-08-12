/**
 * Requests API functions.
 *
 * Covers the paginated request list and single-request detail endpoints.
 */

import client from './client';

/* ── Types ────────────────────────────────────────────────────────────── */

export interface RequestOut {
  id: string;
  timestamp: string;
  provider: string;
  model: string;
  endpoint: string;
  prompt: string;
  response: string | null;
  prompt_tokens: number;
  completion_tokens: number;
  total_tokens: number;
  latency_ms: number;
  estimated_cost: number;
  status: string;
  error_message: string | null;
  created_at: string;
}

export interface RequestListResponse {
  items: RequestOut[];
  total: number;
  page: number;
  page_size: number;
}

export interface RequestListParams {
  page?: number;
  page_size?: number;
  provider?: string;
  model?: string;
  status?: string;
  endpoint?: string;
  date_start?: string;
  date_end?: string;
}

/* ── API calls ────────────────────────────────────────────────────────── */

export async function fetchRequests(params?: RequestListParams): Promise<RequestListResponse> {
  const { data } = await client.get<RequestListResponse>('/requests', { params });
  return data;
}

export async function fetchRequestById(id: string): Promise<RequestOut> {
  const { data } = await client.get<RequestOut>(`/requests/${id}`);
  return data;
}
