import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getQualitySummary, getRecentEvaluations, evaluateRequest } from '../api/quality';

export const useQualitySummary = () => {
  return useQuery({
    queryKey: ['qualitySummary'],
    queryFn: getQualitySummary,
  });
};

export const useRecentEvaluations = () => {
  return useQuery({
    queryKey: ['recentEvaluations'],
    queryFn: getRecentEvaluations,
  });
};

export const useEvaluateRequestMutation = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (requestId: string) => evaluateRequest(requestId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['qualitySummary'] });
      queryClient.invalidateQueries({ queryKey: ['recentEvaluations'] });
    },
  });
};
