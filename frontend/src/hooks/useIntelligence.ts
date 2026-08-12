import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getIntelligenceStats, analyzePrompt, generateEmbedding } from '../api/intelligence';
import type { AnalyzeRequestPayload } from '../api/intelligence';

export const useIntelligenceStats = () => {
  return useQuery({
    queryKey: ['intelligenceStats'],
    queryFn: getIntelligenceStats,
  });
};

export const useAnalyzePromptMutation = () => {
  return useMutation({
    mutationFn: (payload: AnalyzeRequestPayload) => analyzePrompt(payload),
  });
};

export const useGenerateEmbeddingMutation = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (requestId: string) => generateEmbedding(requestId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['intelligenceStats'] });
    },
  });
};
