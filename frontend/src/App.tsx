/**
 * App — root component with React Router and React Query providers.
 */

import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import Layout from './components/Layout';
import OverviewPage from './pages/OverviewPage';
import CostPage from './pages/CostPage';
import ProvidersPage from './pages/ProvidersPage';
import RequestsPage from './pages/RequestsPage';
import AdvisorPage from './pages/AdvisorPage';
import IntelligencePage from './pages/IntelligencePage';
import QualityPage from './pages/QualityPage';
import ReportsPage from './pages/ReportsPage';
import PlaygroundPage from './pages/PlaygroundPage';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      staleTime: 10_000,
      refetchOnWindowFocus: false,
    },
  },
});

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route element={<Layout />}>
            <Route path="/" element={<OverviewPage />} />
            <Route path="/cost" element={<CostPage />} />
            <Route path="/providers" element={<ProvidersPage />} />
            <Route path="/requests" element={<RequestsPage />} />
            <Route path="/advisor" element={<AdvisorPage />} />
            <Route path="/intelligence" element={<IntelligencePage />} />
            <Route path="/quality" element={<QualityPage />} />
            <Route path="/reports" element={<ReportsPage />} />
            <Route path="/playground" element={<PlaygroundPage />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
}
