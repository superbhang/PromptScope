import { useState } from 'react';
import { useRecommendations, useAnalyzeMutation, useResolveMutation } from '../hooks/useAdvisor';
import LoadingSpinner from '../components/LoadingSpinner';

const CATEGORY_STYLES: Record<string, { icon: string, color: string, bg: string, btn: string }> = {
  Cost: {
    icon: 'savings',
    color: 'text-tertiary',
    bg: 'bg-tertiary/10 border-tertiary/20',
    btn: 'bg-tertiary text-[#1E1E20] hover:bg-tertiary/90'
  },
  Latency: {
    icon: 'speed',
    color: 'text-secondary',
    bg: 'bg-secondary/10 border-secondary/20',
    btn: 'bg-secondary text-[#1E1E20] hover:bg-secondary/90'
  },
  Quality: {
    icon: 'auto_awesome',
    color: 'text-primary',
    bg: 'bg-primary/10 border-primary/20',
    btn: 'bg-primary text-[#1E1E20] hover:bg-primary/90'
  },
  Prompt: {
    icon: 'edit_note',
    color: 'text-primary',
    bg: 'bg-primary/10 border-primary/20',
    btn: 'bg-primary text-[#1E1E20] hover:bg-primary/90'
  },
  Provider: {
    icon: 'warning',
    color: 'text-error',
    bg: 'bg-error/10 border-error/20',
    btn: 'bg-error text-on-error hover:bg-error/90'
  },
};

export default function AdvisorPage() {
  const [showResolved, setShowResolved] = useState(false);
  const { data: recommendations, isLoading, error } = useRecommendations(showResolved);
  
  const analyzeMutation = useAnalyzeMutation();
  const resolveMutation = useResolveMutation();

  const handleAnalyze = () => {
    analyzeMutation.mutate();
  };

  const handleResolve = (id: string) => {
    resolveMutation.mutate(id);
  };

  if (isLoading && !recommendations) return <LoadingSpinner />;
  if (error) return <div className="text-error p-8">Failed to load recommendations.</div>;

  const activeRecs = recommendations?.filter(r => !r.resolved) || [];
  const resolvedRecs = recommendations?.filter(r => r.resolved) || [];

  return (
    <div className="flex-1 flex flex-col gap-8 animate-fade-in max-w-container-max mx-auto h-full pb-12">
      {/* Page Header */}
      <div className="flex flex-col gap-4 p-8 rounded-3xl border border-white/10 relative overflow-hidden bg-surface-container/50">
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top_right,_var(--tw-gradient-stops))] from-primary/10 via-transparent to-transparent pointer-events-none"></div>
        <div className="relative z-10 flex flex-col md:flex-row justify-between items-start md:items-end gap-6">
          <div>
            <h2 className="font-headline-lg text-3xl text-on-surface font-semibold mb-2">AI Advisor Optimisations</h2>
            <p className="font-body-lg text-sm md:text-base text-on-surface-variant max-w-2xl">
              Our intelligence engine has identified actionable recommendations to improve performance and reduce costs across your active workflows.
            </p>
          </div>
          <button
            onClick={handleAnalyze}
            disabled={analyzeMutation.isPending}
            className="flex-shrink-0 px-6 py-2.5 rounded-full font-label-sm text-sm font-semibold bg-white text-[#1E1E20] hover:bg-white/90 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-[0_0_15px_rgba(255,255,255,0.2)]"
          >
            {analyzeMutation.isPending ? 'Analyzing Telemetry...' : 'Run Analysis'}
          </button>
        </div>
        
        {analyzeMutation.isSuccess && (
          <div className="relative z-10 mt-2 bg-[#4CAF50]/10 border border-[#81C784]/20 rounded-xl p-4 flex items-center gap-3 animate-slide-up">
            <span className="material-symbols-outlined text-[#81C784]">check_circle</span>
            <p className="text-sm text-[#81C784]">
              Analysis complete. Generated {analyzeMutation.data?.recommendations_generated} new recommendations.
            </p>
          </div>
        )}
      </div>

      {/* Recommendations Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6">
        {activeRecs.length === 0 ? (
          <div className="col-span-full bg-surface-container rounded-2xl p-12 text-center border border-white/5">
            <span className="material-symbols-outlined text-4xl text-on-surface-variant opacity-50 mb-4 block">auto_awesome</span>
            <p className="text-on-surface">Your infrastructure is fully optimized.</p>
            <p className="text-sm text-on-surface-variant mt-2">Run an analysis to check for new insights.</p>
          </div>
        ) : (
          activeRecs.map((rec) => {
            const style = CATEGORY_STYLES[rec.category] || CATEGORY_STYLES['Quality'];
            return (
              <div key={rec.id} className="glass-panel rounded-2xl p-6 flex flex-col h-full relative overflow-hidden group hover:-translate-y-1 transition-transform">
                <div className={`absolute top-0 right-0 w-32 h-32 rounded-full blur-3xl opacity-20 transition-colors pointer-events-none ${style.color.replace('text-', 'bg-')}`}></div>
                
                <div className="flex justify-between items-start mb-4 relative z-10">
                  <div className="w-10 h-10 rounded-xl bg-surface-container-high border border-white/5 flex items-center justify-center">
                    <span className={`material-symbols-outlined ${style.color}`} style={{ fontVariationSettings: "'FILL' 1" }}>
                      {style.icon}
                    </span>
                  </div>
                  <span className={`px-3 py-1 rounded-full text-xs font-medium border ${style.bg} ${style.color}`}>
                    {rec.category}
                  </span>
                </div>
                
                <h3 className="font-headline-md text-xl text-on-surface font-semibold mb-3 relative z-10">
                  {rec.title}
                </h3>
                
                <p className="font-body-md text-sm text-on-surface-variant mb-6 flex-grow relative z-10">
                  {rec.description}
                </p>
                
                <div className="flex items-center gap-4 mb-6 p-4 rounded-xl bg-background/50 border border-white/5 relative z-10">
                  <div className="flex flex-col">
                    <span className="text-xs text-on-surface-variant uppercase tracking-wider mb-1">Confidence</span>
                    <span className={`text-2xl font-semibold ${style.color}`}>
                      {(rec.confidence * 100).toFixed(0)}%
                    </span>
                  </div>
                </div>
                
                <div className="flex items-center justify-between gap-4 mt-auto relative z-10">
                  <button
                    onClick={() => handleResolve(rec.id)}
                    disabled={resolveMutation.isPending && resolveMutation.variables === rec.id}
                    className="flex-1 py-3 rounded-full text-sm font-semibold border border-white/10 hover:bg-white/5 transition-colors text-on-surface flex items-center justify-center gap-2"
                  >
                    <span className="material-symbols-outlined text-[18px]">done</span>
                    Dismiss
                  </button>
                  <button className={`flex-1 py-3 rounded-full text-sm font-semibold transition-colors flex items-center justify-center gap-2 ${style.btn}`}>
                    Apply
                    <span className="material-symbols-outlined text-[18px]">arrow_forward</span>
                  </button>
                </div>
              </div>
            );
          })
        )}
      </div>

      {/* Resolved Recommendations Toggle */}
      <section className="pt-8 border-t border-white/5 mt-4">
        <button 
          onClick={() => setShowResolved(!showResolved)}
          className="text-sm font-medium text-on-surface-variant hover:text-on-surface transition-colors flex items-center gap-2"
        >
          {showResolved ? 'Hide' : 'Show'} Resolved History
        </button>

        {showResolved && resolvedRecs.length > 0 && (
          <div className="mt-6 space-y-3">
            {resolvedRecs.map(rec => (
              <div key={rec.id} className="bg-surface-container rounded-xl p-4 flex items-center justify-between opacity-60 border border-white/5">
                <div className="flex items-center gap-4">
                  <span className="material-symbols-outlined text-[#81C784]">check_circle</span>
                  <div>
                    <h4 className="text-sm font-medium text-on-surface line-through">{rec.title}</h4>
                    <p className="text-xs text-on-surface-variant">{rec.category}</p>
                  </div>
                </div>
                <span className="text-xs text-on-surface-variant">
                  {new Date(rec.created_at).toLocaleDateString()}
                </span>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
