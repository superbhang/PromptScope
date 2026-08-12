import client from './client';

export interface SimilarPrompt {
  request_id: string;
  prompt: string;
  similarity: number;
  timestamp: string;
  endpoint: string;
}

export interface AnalyzeRequestPayload {
  prompt: string;
  threshold?: number;
  top_k?: number;
}

export interface IntelligenceStats {
  total_embeddings: number;
}

export const getIntelligenceStats = async (): Promise<IntelligenceStats> => {
  const { data } = await client.get<IntelligenceStats>('/intelligence/stats');
  return data;
};

export const analyzePrompt = async (payload: AnalyzeRequestPayload): Promise<SimilarPrompt[]> => {
  const { data } = await client.post<SimilarPrompt[]>('/intelligence/analyze', payload);
  return data;
};

export const generateEmbedding = async (requestId: string): Promise<void> => {
  await client.post(`/intelligence/embeddings/generate/${requestId}`);
};
