/**
 * React Query hooks for analytics data.
 *
 * Each hook wraps a fetch function with caching, refetching, and
 * loading/error state management.
 */

import { useQuery } from '@tanstack/react-query';
import {
  fetchOverview,
  fetchCost,
  fetchProviders,
  type DateFilter,
} from '../api/analytics';

/**
 * Fetch the platform overview KPIs.
 * Refetches every 30 seconds to keep dashboard cards fresh.
 */
export function useOverview(params?: DateFilter) {
  return useQuery({
    queryKey: ['analytics', 'overview', params],
    queryFn: () => fetchOverview(params),
    refetchInterval: 30_000,
  });
}

/**
 * Fetch detailed cost analytics.
 */
export function useCost(params?: DateFilter) {
  return useQuery({
    queryKey: ['analytics', 'cost', params],
    queryFn: () => fetchCost(params),
    refetchInterval: 30_000,
  });
}

/**
 * Fetch per-provider comparison analytics.
 */
export function useProviders(params?: DateFilter) {
  return useQuery({
    queryKey: ['analytics', 'providers', params],
    queryFn: () => fetchProviders(params),
    refetchInterval: 30_000,
  });
}
