import client from './client';

export interface Recommendation {
  id: string;
  title: string;
  description: string;
  category: 'Cost' | 'Latency' | 'Quality' | 'Prompt' | 'Provider';
  confidence: number;
  resolved: boolean;
  created_at: string;
}

export interface AnalyzeResponse {
  message: string;
  recommendations_generated: number;
}

export const getRecommendations = async (includeResolved: boolean = false): Promise<Recommendation[]> => {
  const { data } = await client.get<Recommendation[]>('/advisor/recommendations', {
    params: { include_resolved: includeResolved }
  });
  return data;
};

export const runAdvisorAnalysis = async (): Promise<AnalyzeResponse> => {
  const { data } = await client.post<AnalyzeResponse>('/advisor/analyze');
  return data;
};

export const resolveRecommendation = async (id: string): Promise<Recommendation> => {
  const { data } = await client.patch<Recommendation>(`/advisor/recommendations/${id}/resolve`);
  return data;
};
