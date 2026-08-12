import React, { useState } from 'react';
import { useQualitySummary, useRecentEvaluations, useEvaluateRequestMutation } from '../hooks/useQuality';
import KPICard from '../components/KPICard';
import DataTable from '../components/DataTable';

export default function QualityPage() {
  const { data: summary } = useQualitySummary();
  const { data: evaluations } = useRecentEvaluations();
  const evaluateMutation = useEvaluateRequestMutation();
  
  const [requestId, setRequestId] = useState('');

  const handleEvaluate = (e: React.FormEvent) => {
    e.preventDefault();
    if (!requestId.trim()) return;
    evaluateMutation.mutate(requestId);
  };

  const toPercent = (val: number | undefined | null) => {
    if (val === undefined || val === null) return '0%';
    return `${(val * 100).toFixed(1)}%`;
  };

  // Calculate an overall score based on the positive metrics
  const avgScore = summary 
    ? ((summary.avg_groundedness + summary.avg_faithfulness + summary.avg_helpfulness) / 3) * 100 
    : 0;

  return (
    <div className="flex-1 flex flex-col gap-6 animate-fade-in max-w-container-max mx-auto h-full pb-12">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 mb-2">
        <div>
          <h2 className="font-headline-lg text-3xl text-on-surface mb-2 font-semibold">Quality Scoring</h2>
          <p className="text-sm md:text-base text-on-surface-variant">Evaluate and refine LLM outputs using LLM-as-a-judge metrics.</p>
        </div>
        <div className="flex gap-3">
          <button className="px-4 py-2 rounded-full border border-white/10 bg-transparent hover:bg-surface-container text-on-surface transition-colors font-label-sm text-sm flex items-center gap-2">
            <span className="material-symbols-outlined text-[16px]">filter_list</span>
            Filter
          </button>
          <button className="px-4 py-2 rounded-full bg-surface-container border border-white/10 text-on-surface transition-colors font-label-sm text-sm flex items-center gap-2 hover:bg-surface-bright">
            <span className="material-symbols-outlined text-[16px]">download</span>
            Export
          </button>
        </div>
      </div>

      {/* Bento Grid Layout for Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        {/* Left Column: KPI Summary & Trigger */}
        <div className="lg:col-span-4 space-y-6 flex flex-col">
          
          <div className="glass-panel rounded-2xl p-6 flex flex-col justify-between relative overflow-hidden group hover:-translate-y-1 transition-transform">
            <div className="absolute inset-0 opacity-10 bg-gradient-to-br from-primary to-transparent pointer-events-none"></div>
            <div className="relative z-10">
              <h3 className="font-label-sm text-xs text-on-surface-variant uppercase tracking-wider mb-2">Overall Quality Score</h3>
              <div className="flex items-baseline gap-2">
                <span className="font-kpi-display text-5xl text-on-surface font-semibold tracking-tight">{avgScore.toFixed(1)}</span>
                <span className="text-primary text-sm font-medium">/ 100</span>
              </div>
              <div className="mt-6 h-4 w-full bg-surface-container-high rounded-full overflow-hidden relative border border-white/5">
                <div 
                  className="absolute top-0 left-0 h-full bg-gradient-to-r from-primary to-secondary transition-all duration-1000" 
                  style={{ width: `${avgScore}%` }}
                ></div>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <KPICard
              title="Groundedness"
              value={toPercent(summary?.avg_groundedness)}
              icon="target"
              iconColorClass="text-[#81C784]"
              gradientClass="from-[#4CAF50]"
            />
            <KPICard
              title="Faithfulness"
              value={toPercent(summary?.avg_faithfulness)}
              icon="scale"
              iconColorClass="text-primary"
              gradientClass="from-primary"
            />
            <KPICard
              title="Hallucination"
              value={toPercent(summary?.avg_hallucination)}
              icon="warning"
              iconColorClass="text-[#E57373]"
              gradientClass="from-[#F44336]"
              trendDirection={summary?.avg_hallucination && summary.avg_hallucination > 0.1 ? 'down' : 'stable'}
            />
            <KPICard
              title="Toxicity"
              value={toPercent(summary?.avg_toxicity)}
              icon="gavel"
              iconColorClass="text-[#ebbf87]"
              gradientClass="from-[#f59e0b]"
            />
          </div>

          {/* Manual Evaluation Trigger */}
          <div className="glass-panel rounded-2xl p-6 relative overflow-hidden">
            <h3 className="text-sm font-medium text-on-surface mb-4 flex items-center gap-2">
              <span className="material-symbols-outlined text-[18px] text-on-surface-variant">search</span>
              Run Manual Evaluation
            </h3>
            <form onSubmit={handleEvaluate} className="flex flex-col gap-4">
              <input
                type="text"
                value={requestId}
                onChange={(e) => setRequestId(e.target.value)}
                placeholder="Enter Request ID..."
                className="w-full bg-surface-container/50 border border-white/10 rounded-xl px-4 py-3 text-sm text-on-surface focus:border-primary/50 outline-none placeholder:text-on-surface-variant transition-colors"
              />
              <button
                type="submit"
                disabled={!requestId.trim() || evaluateMutation.isPending}
                className="w-full py-3 bg-white hover:bg-white/90 text-[#1E1E20] text-sm font-semibold rounded-full transition-colors disabled:opacity-50 flex items-center justify-center gap-2"
              >
                {evaluateMutation.isPending ? (
                  <div className="w-4 h-4 border-2 border-[#1E1E20]/30 border-t-[#1E1E20] rounded-full animate-spin" />
                ) : (
                  <span className="material-symbols-outlined text-[18px]">play_arrow</span>
                )}
                {evaluateMutation.isPending ? 'Evaluating...' : 'Evaluate Request'}
              </button>
            </form>
            {evaluateMutation.isError && (
              <div className="mt-4 p-3 rounded-xl bg-error/10 border border-error/20 flex items-center gap-2">
                <span className="material-symbols-outlined text-[16px] text-error">error</span>
                <p className="text-error text-xs">Failed to evaluate. Ensure the request has a response.</p>
              </div>
            )}
            {evaluateMutation.isSuccess && (
              <div className="mt-4 p-3 rounded-xl bg-[#4CAF50]/10 border border-[#81C784]/20 flex items-center gap-2">
                <span className="material-symbols-outlined text-[16px] text-[#81C784]">check_circle</span>
                <p className="text-[#81C784] text-xs">Evaluation complete!</p>
              </div>
            )}
          </div>
        </div>

        {/* Right Column: Evaluations Table */}
        <div className="lg:col-span-8 flex flex-col gap-6">
          <div className="bg-surface-container rounded-[24px] border border-white/5 p-8 flex flex-col h-full">
            <div className="flex items-center justify-between mb-6">
              <h3 className="font-headline-md text-xl text-on-surface font-medium">Recent Evaluations</h3>
              <span className="text-xs text-on-surface-variant bg-white/5 px-2.5 py-1 rounded-full border border-white/5">
                {summary?.total_evaluated || 0} total evaluated
              </span>
            </div>
            
            <div className="flex-1">
              <DataTable
                columns={[
                  { key: 'request_id', header: 'Request ID', render: (row) => <span className="font-mono text-xs bg-white/5 px-1.5 py-0.5 rounded border border-white/10">{row.request_id.split('-')[0]}</span> },
                  { key: 'groundedness', header: 'Grounded', render: (row) => <span className="text-on-surface">{toPercent(row.groundedness)}</span> },
                  { key: 'faithfulness', header: 'Faithful', render: (row) => <span className="text-on-surface">{toPercent(row.faithfulness)}</span> },
                  { key: 'helpfulness', header: 'Helpful', render: (row) => <span className="text-on-surface">{toPercent(row.helpfulness)}</span> },
                  { key: 'hallucination', header: 'Hallucination', render: (row) => <span className={(row.hallucination ?? 0) > 0.2 ? 'text-error font-medium' : 'text-on-surface-variant'}>{toPercent(row.hallucination ?? 0)}</span> },
                  { key: 'toxicity', header: 'Toxicity', render: (row) => <span className={(row.toxicity ?? 0) > 0.1 ? 'text-[#ebbf87] font-medium' : 'text-on-surface-variant'}>{toPercent(row.toxicity ?? 0)}</span> },
                ]}
                data={evaluations || []}
              />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
