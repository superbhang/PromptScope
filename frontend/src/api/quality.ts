import client from './client';

export interface QualityScore {
  request_id: string;
  hallucination: number | null;
  groundedness: number | null;
  helpfulness: number | null;
  faithfulness: number | null;
  toxicity: number | null;
  evaluated_at: string;
}

export interface QualityMetricsSummary {
  total_evaluated: number;
  avg_hallucination: number;
  avg_groundedness: number;
  avg_helpfulness: number;
  avg_faithfulness: number;
  avg_toxicity: number;
}

export const getQualitySummary = async (): Promise<QualityMetricsSummary> => {
  const { data } = await client.get<QualityMetricsSummary>('/quality/summary');
  return data;
};

export const getRecentEvaluations = async (): Promise<QualityScore[]> => {
  const { data } = await client.get<QualityScore[]>('/quality/scores');
  return data;
};

export const evaluateRequest = async (requestId: string): Promise<QualityScore> => {
  const { data } = await client.post<QualityScore>(`/quality/evaluate/${requestId}`);
  return data;
};
