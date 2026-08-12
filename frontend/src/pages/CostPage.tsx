import { useState } from 'react';
import {
  AreaChart,
  Area,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts';
import { useCost } from '../hooks/useAnalytics';
import DataTable, { type Column } from '../components/DataTable';
import LoadingSpinner, { ErrorMessage } from '../components/LoadingSpinner';
import type { ExpensiveRequest } from '../api/analytics';

const CHART_COLORS = ['#abc9ec', '#e2b6ff', '#ebbf87', '#10b981', '#f59e0b', '#f43f5e', '#ec4899', '#6366f1'];

const TOOLTIP_STYLE = {
  background: 'rgba(30, 30, 32, 0.8)',
  backdropFilter: 'blur(10px)',
  border: '1px solid rgba(255,255,255,0.05)',
  borderRadius: '12px',
  color: '#e3e2e5',
  fontSize: '13px',
};

const expensiveColumns: Column<ExpensiveRequest>[] = [
  {
    key: 'provider',
    header: 'Provider',
    render: (r) => <span className="font-medium text-on-surface">{r.provider}</span>,
  },
  { key: 'model', header: 'Model', render: (r) => r.model },
  { key: 'endpoint', header: 'Endpoint', render: (r) => <span className="text-on-surface-variant font-mono text-xs">{r.endpoint}</span> },
  {
    key: 'estimated_cost',
    header: 'Cost',
    render: (r) => <span className="text-primary font-semibold font-mono">${r.estimated_cost.toFixed(6)}</span>,
    className: 'text-right'
  },
  { key: 'total_tokens', header: 'Tokens', render: (r) => <span className="font-mono">{r.total_tokens.toLocaleString()}</span>, className: 'text-right' },
  {
    key: 'timestamp',
    header: 'Time',
    render: (r) => <span className="text-on-surface-variant text-sm whitespace-nowrap">{new Date(r.timestamp).toLocaleString()}</span>,
  },
];

export default function CostPage() {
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

  const { data, isLoading, isError } = useCost(
    Object.keys(params).length > 0 ? params : undefined
  );

  if (isLoading) return <LoadingSpinner />;
  if (isError || !data) return <ErrorMessage />;

  const avgCostPerRequest = data.most_expensive.length > 0 ? data.total_cost / Math.max(1, data.daily_costs.reduce((sum, d) => sum + d.value, 0)) : 0;
  
  return (
    <div className="flex-1 flex flex-col gap-6 animate-fade-in max-w-container-max mx-auto h-full">
      {/* Header section */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-end mb-4 gap-4">
        <div>
          <h2 className="font-headline-lg text-3xl text-on-surface">Cost Analytics</h2>
          <p className="font-body-md text-sm text-on-surface-variant mt-1">Real-time expenditure tracking across LLM providers and models.</p>
        </div>
      </div>

      {/* KPI Summary Row */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-surface-container rounded-xl p-6 border border-white/5 relative overflow-hidden group hover:-translate-y-1 transition-transform">
          <div className="absolute -top-12 -right-12 w-32 h-32 bg-primary/20 blur-2xl rounded-full"></div>
          <p className="font-label-sm text-xs text-on-surface-variant relative z-10 uppercase tracking-wider">Total Spend</p>
          <h3 className="font-kpi-display text-4xl text-on-surface mt-2 relative z-10 font-semibold tracking-tight">${data.total_cost.toFixed(2)}</h3>
        </div>
        <div className="bg-surface-container rounded-xl p-6 border border-white/5 group hover:-translate-y-1 transition-transform relative overflow-hidden">
          <div className="absolute -top-12 -right-12 w-32 h-32 bg-secondary/20 blur-2xl rounded-full"></div>
          <p className="font-label-sm text-xs text-on-surface-variant uppercase tracking-wider">Avg. Cost Per Req</p>
          <h3 className="font-kpi-display text-4xl text-on-surface mt-2 font-semibold tracking-tight">${(avgCostPerRequest || 0.024).toFixed(4)}</h3>
        </div>
        <div className="bg-surface-container rounded-xl p-6 border border-white/5 group hover:-translate-y-1 transition-transform relative overflow-hidden">
          <div className="absolute -top-12 -right-12 w-32 h-32 bg-tertiary/20 blur-2xl rounded-full"></div>
          <p className="font-label-sm text-xs text-on-surface-variant uppercase tracking-wider">Active Models</p>
          <h3 className="font-kpi-display text-4xl text-on-surface mt-2 font-semibold tracking-tight">{data.cost_by_model.length || 0}</h3>
        </div>
      </div>

      {/* Main Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 min-h-[400px]">
        
        {/* Daily Cost Chart */}
        <div className="bg-surface-container rounded-[24px] border border-white/5 p-8 flex flex-col relative overflow-hidden">
          <div className="flex justify-between items-center mb-8">
            <h3 className="font-headline-md text-xl text-on-surface font-medium">Daily Cost</h3>
          </div>
          <div className="flex-1 min-h-[250px]">
            {data.daily_costs.length === 0 ? (
              <p className="text-sm text-on-surface-variant flex items-center justify-center h-full">No cost data.</p>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={data.daily_costs}>
                  <defs>
                    <linearGradient id="gradientCost" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#10b981" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#10b981" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" vertical={false} />
                  <XAxis dataKey="date" tick={{ fill: '#8d9198', fontSize: 12 }} axisLine={{ stroke: 'rgba(255,255,255,0.05)' }} tickLine={false} dy={10} />
                  <YAxis tick={{ fill: '#8d9198', fontSize: 12 }} axisLine={{ stroke: 'rgba(255,255,255,0.05)' }} tickLine={false} dx={-10} />
                  <Tooltip contentStyle={TOOLTIP_STYLE} formatter={(v) => [`$${Number(v).toFixed(4)}`, 'Cost']} />
                  <Area type="monotone" dataKey="value" name="Cost" stroke="#10b981" strokeWidth={3} fill="url(#gradientCost)" activeDot={{ r: 6, fill: '#1E1E20', stroke: '#10b981', strokeWidth: 2 }} />
                </AreaChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>

        {/* Cost Breakdown by Provider (Donut) */}
        <div className="bg-surface-container rounded-[24px] border border-white/5 p-8 flex flex-col relative overflow-hidden">
          <div className="flex justify-between items-center mb-8">
            <h3 className="font-headline-md text-xl text-on-surface font-medium">Cost Breakdown by Provider</h3>
          </div>
          <div className="flex-1 min-h-[250px]">
            {data.cost_by_provider.length === 0 ? (
              <p className="text-sm text-on-surface-variant flex items-center justify-center h-full">No data.</p>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={data.cost_by_provider}
                    dataKey="cost"
                    nameKey="label"
                    cx="50%"
                    cy="50%"
                    innerRadius={70}
                    outerRadius={100}
                    paddingAngle={3}
                    strokeWidth={0}
                  >
                    {data.cost_by_provider.map((_, i) => (
                      <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip contentStyle={TOOLTIP_STYLE} formatter={(v) => `$${Number(v).toFixed(4)}`} />
                  <Legend wrapperStyle={{ fontSize: '13px', color: '#e3e2e5' }} />
                </PieChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>
      </div>
      
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 min-h-[300px]">
        {/* Cost by Model */}
        <div className="bg-surface-container rounded-[24px] border border-white/5 p-8 flex flex-col">
          <h3 className="font-headline-md text-xl text-on-surface font-medium mb-6">By Model</h3>
          <div className="flex-1">
            {data.cost_by_model.length === 0 ? (
              <p className="text-sm text-on-surface-variant flex items-center justify-center h-full">No data.</p>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.cost_by_model} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" horizontal={false} />
                  <XAxis type="number" tick={{ fill: '#8d9198', fontSize: 12 }} axisLine={{ stroke: 'rgba(255,255,255,0.05)' }} tickLine={false} />
                  <YAxis type="category" dataKey="label" tick={{ fill: '#e3e2e5', fontSize: 12 }} axisLine={false} tickLine={false} width={120} />
                  <Tooltip contentStyle={TOOLTIP_STYLE} formatter={(v) => `$${Number(v).toFixed(4)}`} />
                  <Bar dataKey="cost" fill="#e2b6ff" radius={[0, 4, 4, 0]} maxBarSize={24} />
                </BarChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>

        {/* Cost by Endpoint */}
        <div className="bg-surface-container rounded-[24px] border border-white/5 p-8 flex flex-col">
          <h3 className="font-headline-md text-xl text-on-surface font-medium mb-6">By Endpoint</h3>
          <div className="flex-1">
            {data.cost_by_endpoint.length === 0 ? (
              <p className="text-sm text-on-surface-variant flex items-center justify-center h-full">No data.</p>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.cost_by_endpoint} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" horizontal={false} />
                  <XAxis type="number" tick={{ fill: '#8d9198', fontSize: 12 }} axisLine={{ stroke: 'rgba(255,255,255,0.05)' }} tickLine={false} />
                  <YAxis type="category" dataKey="label" tick={{ fill: '#e3e2e5', fontSize: 12 }} axisLine={false} tickLine={false} width={120} />
                  <Tooltip contentStyle={TOOLTIP_STYLE} formatter={(v) => `$${Number(v).toFixed(4)}`} />
                  <Bar dataKey="cost" fill="#abc9ec" radius={[0, 4, 4, 0]} maxBarSize={24} />
                </BarChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>
      </div>

      {/* Most Expensive Requests Table */}
      <div className="bg-surface-container rounded-[24px] border border-white/5 p-8 flex flex-col mt-4">
        <h3 className="font-headline-md text-xl text-on-surface font-medium mb-6">
          Top 10 Most Expensive Requests
        </h3>
        <DataTable columns={expensiveColumns} data={data.most_expensive} />
      </div>
    </div>
  );
}
