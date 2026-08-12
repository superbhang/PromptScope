import { useState } from 'react';
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts';
import { useProviders } from '../hooks/useAnalytics';
import LoadingSpinner, { ErrorMessage } from '../components/LoadingSpinner';

const PROVIDER_COLORS: Record<string, string> = {
  OpenAI: '#abc9ec',
  Gemini: '#10b981',
  Anthropic: '#e2b6ff',
  DeepSeek: '#ebbf87',
};

const getColor = (provider: string) => PROVIDER_COLORS[provider] ?? '#6366f1';

const TOOLTIP_STYLE = {
  background: 'rgba(30, 30, 32, 0.8)',
  backdropFilter: 'blur(10px)',
  border: '1px solid rgba(255,255,255,0.05)',
  borderRadius: '12px',
  color: '#e3e2e5',
  fontSize: '13px',
};

export default function ProvidersPage() {
  const [dateEnd] = useState(() => new Date().toISOString().split('T')[0]);
  const [dateStart] = useState(() => {
    const d = new Date();
    d.setDate(d.getDate() - 7);
    return d.toISOString().split('T')[0];
  });

  const params = {
    ...(dateStart && { date_start: `${dateStart}T00:00:00Z` }),
    ...(dateEnd && { date_end: `${dateEnd}T23:59:59Z` }),
  };

  const { data, isLoading, isError } = useProviders(
    Object.keys(params).length > 0 ? params : undefined
  );

  if (isLoading) return <LoadingSpinner />;
  if (isError || !data) return <ErrorMessage />;

  const latencyPivot: Record<string, Record<string, number>> = {};
  const providerNames = new Set<string>();
  for (const pt of data.latency_over_time) {
    if (!latencyPivot[pt.date]) latencyPivot[pt.date] = {};
    latencyPivot[pt.date][pt.provider] = pt.avg_latency_ms;
    providerNames.add(pt.provider);
  }
  const latencyChartData = Object.entries(latencyPivot)
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([date, providers]) => ({ date, ...providers }));

  return (
    <div className="flex-1 flex flex-col gap-6 animate-fade-in max-w-container-max mx-auto h-full">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-end mb-4 gap-4">
        <div>
          <h2 className="font-headline-lg text-3xl text-on-surface">Provider Performance</h2>
          <p className="font-body-md text-sm text-on-surface-variant mt-1">Compare performance across LLM providers.</p>
        </div>
      </div>

      {/* Provider Stats Cards */}
      {data.providers.length === 0 ? (
        <div className="bg-surface-container rounded-xl p-8 text-center border border-white/5">
          <p className="text-sm text-on-surface-variant">No provider data available.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
          {data.providers.map((p) => (
            <div key={p.provider} className="glass-panel rounded-2xl p-6 relative overflow-hidden group hover:-translate-y-1 transition-transform">
              <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r to-transparent opacity-50" style={{ backgroundImage: `linear-gradient(to right, ${getColor(p.provider)}, transparent)` }}></div>
              <div className="flex items-center justify-between mb-6">
                <div className="flex items-center gap-3">
                  <div
                    className="w-10 h-10 rounded-xl flex items-center justify-center bg-white/5 border border-white/10"
                  >
                    <span className="material-symbols-outlined text-on-surface">memory</span>
                  </div>
                  <div>
                    <h3 className="text-lg font-bold text-on-surface">{p.provider}</h3>
                    <span className="text-xs text-on-surface-variant flex items-center gap-1">
                      <span className={`w-2 h-2 rounded-full inline-block ${p.success_rate >= 95 ? 'bg-primary' : 'bg-error'}`}></span>
                      Active
                    </span>
                  </div>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-y-6 gap-x-4">
                <div>
                  <p className="font-label-sm text-xs uppercase tracking-wider text-on-surface-variant mb-1">Requests</p>
                  <p className="text-xl font-semibold text-on-surface">{p.request_count.toLocaleString()}</p>
                </div>
                <div>
                  <p className="font-label-sm text-xs uppercase tracking-wider text-on-surface-variant mb-1">Total Cost</p>
                  <p className="text-xl font-semibold text-primary">${p.total_cost.toFixed(4)}</p>
                </div>
                <div>
                  <p className="font-label-sm text-xs uppercase tracking-wider text-on-surface-variant mb-1">Avg Latency</p>
                  <p className="text-xl font-semibold text-tertiary">{p.avg_latency_ms.toFixed(0)} ms</p>
                </div>
                <div>
                  <p className="font-label-sm text-xs uppercase tracking-wider text-on-surface-variant mb-1">Success Rate</p>
                  <p className={`text-xl font-semibold ${p.success_rate >= 95 ? 'text-[#81C784]' : p.success_rate >= 80 ? 'text-[#ebbf87]' : 'text-[#E57373]'}`}>
                    {p.success_rate.toFixed(1)}%
                  </p>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 min-h-[400px]">
        {/* Latency Over Time */}
        <div className="bg-surface-container rounded-[24px] border border-white/5 p-8 flex flex-col relative overflow-hidden">
          <div className="flex justify-between items-center mb-8">
            <h3 className="font-headline-md text-xl text-on-surface font-medium">Latency Over Time (ms)</h3>
          </div>
          <div className="flex-1 min-h-[250px]">
            {latencyChartData.length === 0 ? (
              <p className="text-sm text-on-surface-variant flex items-center justify-center h-full">No latency data.</p>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={latencyChartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" vertical={false} />
                  <XAxis dataKey="date" tick={{ fill: '#8d9198', fontSize: 12 }} axisLine={{ stroke: 'rgba(255,255,255,0.05)' }} tickLine={false} dy={10} />
                  <YAxis tick={{ fill: '#8d9198', fontSize: 12 }} axisLine={{ stroke: 'rgba(255,255,255,0.05)' }} tickLine={false} dx={-10} />
                  <Tooltip contentStyle={TOOLTIP_STYLE} />
                  <Legend wrapperStyle={{ fontSize: '13px', color: '#e3e2e5' }} />
                  {[...providerNames].map((name) => (
                    <Line
                      key={name}
                      type="monotone"
                      dataKey={name}
                      stroke={getColor(name)}
                      strokeWidth={3}
                      dot={{ r: 4, fill: '#1E1E20', stroke: getColor(name), strokeWidth: 2 }}
                      activeDot={{ r: 6 }}
                    />
                  ))}
                </LineChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>

        {/* Token Usage by Provider */}
        <div className="bg-surface-container rounded-[24px] border border-white/5 p-8 flex flex-col relative overflow-hidden">
          <div className="flex justify-between items-center mb-8">
            <h3 className="font-headline-md text-xl text-on-surface font-medium">Token Usage</h3>
          </div>
          <div className="flex-1 min-h-[250px]">
            {data.token_usage.length === 0 ? (
              <p className="text-sm text-on-surface-variant flex items-center justify-center h-full">No token data.</p>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.token_usage}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" vertical={false} />
                  <XAxis dataKey="provider" tick={{ fill: '#8d9198', fontSize: 12 }} axisLine={{ stroke: 'rgba(255,255,255,0.05)' }} tickLine={false} dy={10} />
                  <YAxis tick={{ fill: '#8d9198', fontSize: 12 }} axisLine={{ stroke: 'rgba(255,255,255,0.05)' }} tickLine={false} dx={-10} />
                  <Tooltip contentStyle={TOOLTIP_STYLE} />
                  <Legend wrapperStyle={{ fontSize: '13px', color: '#e3e2e5' }} />
                  <Bar dataKey="prompt_tokens" name="Prompt Tokens" fill="#abc9ec" radius={[4, 4, 0, 0]} maxBarSize={40} />
                  <Bar dataKey="completion_tokens" name="Completion Tokens" fill="#e2b6ff" radius={[4, 4, 0, 0]} maxBarSize={40} />
                </BarChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
