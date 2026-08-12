import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getReports, generateReport } from '../api/reports';
import type { ReportGenerateRequest } from '../api/reports';

export const useReports = () => {
  return useQuery({
    queryKey: ['reports'],
    queryFn: () => getReports(),
  });
};

export const useGenerateReportMutation = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (payload: ReportGenerateRequest) => generateReport(payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['reports'] });
    },
  });
};
