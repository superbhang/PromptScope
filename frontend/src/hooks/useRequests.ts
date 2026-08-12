/**
 * React Query hooks for request telemetry data.
 */

import { useQuery } from '@tanstack/react-query';
import {
  fetchRequests,
  fetchRequestById,
  type RequestListParams,
} from '../api/requests';

/**
 * Fetch a paginated list of request logs.
 */
export function useRequests(params?: RequestListParams) {
  return useQuery({
    queryKey: ['requests', params],
    queryFn: () => fetchRequests(params),
  });
}

/**
 * Fetch a single request by ID.
 */
export function useRequestDetail(id: string | undefined) {
  return useQuery({
    queryKey: ['requests', id],
    queryFn: () => fetchRequestById(id!),
    enabled: !!id,
  });
}
