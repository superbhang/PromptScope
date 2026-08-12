import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getRecommendations, runAdvisorAnalysis, resolveRecommendation } from '../api/advisor';

export const useRecommendations = (includeResolved: boolean = false) => {
  return useQuery({
    queryKey: ['recommendations', includeResolved],
    queryFn: () => getRecommendations(includeResolved),
    staleTime: 30_000,
  });
};

export const useAnalyzeMutation = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: runAdvisorAnalysis,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['recommendations'] });
    },
  });
};

export const useResolveMutation = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: resolveRecommendation,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['recommendations'] });
    },
  });
};
