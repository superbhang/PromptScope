/**
 * Analytics API functions.
 *
 * Each function maps 1-to-1 with a backend analytics endpoint and
 * returns the parsed JSON response data.
 */

import client from './client';

/* ── Types ────────────────────────────────────────────────────────────── */

export interface TimeSeriesPoint {
  date: string;
  value: number;
}

export interface OverviewData {
  total_requests: number;
  total_cost: number;
  avg_latency_ms: number;
  avg_tokens: number;
  success_rate: number;
  error_rate: number;
  requests_over_time: TimeSeriesPoint[];
}

export interface CostBreakdown {
  label: string;
  cost: number;
}

export interface ExpensiveRequest {
  id: string;
  timestamp: string;
  provider: string;
  model: string;
  endpoint: string;
  estimated_cost: number;
  total_tokens: number;
}

export interface CostData {
  total_cost: number;
  daily_costs: TimeSeriesPoint[];
  cost_by_provider: CostBreakdown[];
  cost_by_model: CostBreakdown[];
  cost_by_endpoint: CostBreakdown[];
  most_expensive: ExpensiveRequest[];
}

export interface ProviderStats {
  provider: string;
  request_count: number;
  total_cost: number;
  avg_latency_ms: number;
  avg_tokens: number;
  success_rate: number;
}

export interface ProviderLatencyPoint {
  date: string;
  provider: string;
  avg_latency_ms: number;
}

export interface ProviderTokenUsage {
  provider: string;
  prompt_tokens: number;
  completion_tokens: number;
}

export interface ProviderData {
  providers: ProviderStats[];
  latency_over_time: ProviderLatencyPoint[];
  token_usage: ProviderTokenUsage[];
}

/* ── Date filter params ───────────────────────────────────────────────── */

export interface DateFilter {
  date_start?: string;
  date_end?: string;
}

/* ── API calls ────────────────────────────────────────────────────────── */

export async function fetchOverview(params?: DateFilter): Promise<OverviewData> {
  const { data } = await client.get<OverviewData>('/analytics/overview', { params });
  return data;
}

export async function fetchCost(params?: DateFilter): Promise<CostData> {
  const { data } = await client.get<CostData>('/analytics/cost', { params });
  return data;
}

export async function fetchProviders(params?: DateFilter): Promise<ProviderData> {
  const { data } = await client.get<ProviderData>('/analytics/providers', { params });
  return data;
}
