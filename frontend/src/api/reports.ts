import client from './client';

export interface Report {
  id: string;
  report_type: 'daily' | 'weekly' | 'monthly';
  start_date: string;
  end_date: string;
  summary_text: string;
  created_at: string;
}

export interface ReportGenerateRequest {
  report_type: 'daily' | 'weekly' | 'monthly';
  start_date: string;
  end_date: string;
}

export const getReports = async (limit: number = 50): Promise<Report[]> => {
  const { data } = await client.get<Report[]>('/reports', { params: { limit } });
  return data;
};

export const generateReport = async (payload: ReportGenerateRequest): Promise<Report> => {
  const { data } = await client.post<Report>('/reports/generate', payload);
  return data;
};
