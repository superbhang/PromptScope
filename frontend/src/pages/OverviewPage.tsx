
import { useState } from 'react';
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts';
import { useOverview } from '../hooks/useAnalytics';
import KPICard from '../components/KPICard';
import LoadingSpinner, { ErrorMessage } from '../components/LoadingSpinner';

export default function OverviewPage() {
  const [dateEnd] = useState(() => new Date().toISOString().split('T')[0]);
  const [dateStart] = useState(() => {
    const d = new Date();
    d.setDate(d.getDate() - 7);
    return d.toISOString().split('T')[0];
  });

  const params = {
    date_start: `${dateStart}T00:00:00Z`,
    date_end: `${dateEnd}T23:59:59Z`,
  };

  const { data, isLoading, isError } = useOverview(params);

  if (isLoading) return <LoadingSpinner />;
  if (isError || !data) return <ErrorMessage />;

  return (
    <div className="flex flex-col gap-8 animate-fade-in max-w-container-max mx-auto">
      {/* Page Title Area */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-end gap-4">
        <div>
          <h2 className="font-headline-lg-mobile md:font-headline-lg text-2xl md:text-3xl text-on-surface font-semibold">PromptScope Overview</h2>
          <p className="font-body-md text-sm text-on-surface-variant mt-1">Real-time telemetry and financial analysis for production LLMs.</p>
        </div>
        {/* Contextual Actions */}
        <div className="flex gap-3">
          <button className="px-4 py-2 rounded-full border border-white/10 hover:bg-surface-container transition-colors flex items-center gap-2 text-sm text-on-surface">
            <span className="material-symbols-outlined text-[18px]">download</span> Export
          </button>
        </div>
      </div>

      {/* KPI Row (Bento Grid Style) */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        <KPICard
          title="Total Requests"
          value={data.total_requests.toLocaleString()}
          icon="data_usage"
          iconColorClass="text-primary"
          gradientClass="from-primary"
          trendValue="Live"
          trendDirection="up"
        />
        <KPICard
          title="Total Cost"
          value={`$${data.total_cost.toFixed(4)}`}
          icon="payments"
          iconColorClass="text-secondary"
          gradientClass="from-secondary"
        />
        <KPICard
          title="Avg Latency"
          value={`${data.avg_latency_ms.toFixed(0)} ms`}
          icon="speed"
          iconColorClass="text-tertiary"
          gradientClass="from-tertiary"
        />
        <KPICard
          title="Error Rate"
          value={`${data.error_rate.toFixed(1)}%`}
          icon="warning"
          iconColorClass="text-error"
          gradientClass="from-error"
          trendLabel={data.error_rate > 5 ? "Critical" : "Stable"}
        />
      </div>

      {/* Main Chart Section */}
      <div className="glass-panel rounded-2xl p-6 flex flex-col min-h-[400px] relative">
        {/* Header */}
        <div className="flex justify-between items-center mb-8 z-10">
          <div>
            <h3 className="font-headline-md text-xl text-on-surface font-medium">Request Volume Over Time</h3>
            <p className="font-body-md text-sm text-on-surface-variant">Daily request counts</p>
          </div>
        </div>

        {/* Chart Canvas Container */}
        <div className="flex-1 relative w-full h-[300px] mt-4">
          {data.requests_over_time.length === 0 ? (
            <p className="text-sm text-on-surface-variant py-8 text-center flex items-center justify-center h-full">
              No request data for the selected period.
            </p>
          ) : (
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data.requests_over_time}>
                <defs>
                  <linearGradient id="chartGradient" x1="0" x2="0" y1="0" y2="1">
                    <stop offset="0%" stopColor="#abc9ec" stopOpacity={0.3} />
                    <stop offset="70%" stopColor="#e2b6ff" stopOpacity={0.05} />
                    <stop offset="100%" stopColor="#121315" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" vertical={false} />
                <XAxis
                  dataKey="date"
                  tick={{ fill: '#8d9198', fontSize: 12 }}
                  axisLine={{ stroke: 'rgba(255,255,255,0.05)' }}
                  tickLine={false}
                  dy={10}
                />
                <YAxis
                  tick={{ fill: '#8d9198', fontSize: 12 }}
                  axisLine={{ stroke: 'rgba(255,255,255,0.05)' }}
                  tickLine={false}
                  dx={-10}
                />
                <Tooltip
                  contentStyle={{
                    background: 'rgba(30, 30, 32, 0.8)',
                    backdropFilter: 'blur(10px)',
                    border: '1px solid rgba(255,255,255,0.05)',
                    borderRadius: '12px',
                    color: '#e3e2e5',
                    fontSize: '13px',
                  }}
                  itemStyle={{ color: '#abc9ec' }}
                />
                <Area
                  type="monotone"
                  dataKey="value"
                  name="Requests"
                  stroke="#abc9ec"
                  strokeWidth={3}
                  fill="url(#chartGradient)"
                  activeDot={{ r: 6, fill: '#1E1E20', stroke: '#abc9ec', strokeWidth: 2 }}
                />
              </AreaChart>
            </ResponsiveContainer>
          )}
        </div>
      </div>
    </div>
  );
}
