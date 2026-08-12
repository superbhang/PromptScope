import React, { useState } from 'react';
import { useIntelligenceStats, useAnalyzePromptMutation } from '../hooks/useIntelligence';

export default function IntelligencePage() {
  const { data: stats } = useIntelligenceStats();
  const analyzeMutation = useAnalyzePromptMutation();
  const [promptText, setPromptText] = useState('');

  const handleAnalyze = (e: React.FormEvent) => {
    e.preventDefault();
    if (!promptText.trim()) return;
    analyzeMutation.mutate({ prompt: promptText, threshold: 0.85, top_k: 5 });
  };

  return (
    <div className="flex-1 flex flex-col gap-6 animate-fade-in max-w-container-max mx-auto h-full pb-12 relative z-10">
      <div className="absolute top-10 left-1/2 -translate-x-1/2 w-[600px] h-[600px] bg-primary/10 blur-[120px] rounded-full pointer-events-none -z-10"></div>
      
      {/* Header section */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 border-b border-white/5 pb-6">
        <div>
          <h2 className="font-headline-lg text-3xl text-on-surface font-semibold tracking-tight mb-2">PromptScope Intelligence</h2>
          <p className="font-body-md text-sm md:text-base text-on-surface-variant max-w-2xl">
            Semantic understanding, duplicate detection, and prompt clustering across all connected LLM endpoints.
          </p>
        </div>
        <div className="flex gap-2">
          <button className="flex items-center gap-2 px-4 py-2 rounded-full border border-white/10 text-on-surface font-label-sm text-sm hover:bg-white/5 transition-colors">
            <span className="material-symbols-outlined text-[16px]">filter_list</span>
            Filter
          </button>
          <button className="flex items-center gap-2 px-4 py-2 rounded-full border border-white/10 text-on-surface font-label-sm text-sm hover:bg-white/5 transition-colors">
            <span className="material-symbols-outlined text-[16px]">download</span>
            Export
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-12 gap-6">
        {/* Semantic Analyzer */}
        <div className="md:col-span-8 glass-panel rounded-2xl p-6 flex flex-col relative overflow-hidden group">
          <div className="absolute top-0 right-0 w-48 h-48 bg-primary/5 rounded-full blur-3xl group-hover:bg-primary/10 transition-colors pointer-events-none"></div>
          <div className="flex justify-between items-center mb-6 relative z-10">
            <h3 className="font-headline-md text-xl text-on-surface font-medium">Semantic Analyzer</h3>
            <div className="flex items-center gap-2 bg-surface-container/50 rounded-full p-1 border border-white/5">
              <button className="px-3 py-1 rounded-full bg-surface-container text-on-surface font-label-sm text-xs border border-white/5 shadow-sm">Search</button>
              <button className="px-3 py-1 rounded-full text-on-surface-variant hover:text-on-surface font-label-sm text-xs">Clusters</button>
            </div>
          </div>
          
          <form onSubmit={handleAnalyze} className="space-y-4 relative z-10">
            <div className="relative">
              <span className="material-symbols-outlined absolute left-4 top-4 text-on-surface-variant">search</span>
              <textarea
                value={promptText}
                onChange={(e) => setPromptText(e.target.value)}
                placeholder="Paste a prompt here to find historical duplicates or semantically similar requests..."
                className="w-full bg-surface-container-lowest/50 border border-white/10 rounded-xl p-4 pl-12 text-sm text-on-surface 
                           focus:border-primary/50 focus:ring-1 focus:ring-primary/50 outline-none
                           placeholder:text-on-surface-variant min-h-[120px] resize-none transition-all"
              />
            </div>
            <div className="flex justify-end">
              <button
                type="submit"
                disabled={!promptText.trim() || analyzeMutation.isPending}
                className="px-6 py-2 bg-primary hover:bg-primary/90 text-[#1E1E20] text-sm font-semibold rounded-full
                           transition-all disabled:opacity-50 disabled:cursor-not-allowed shadow-[0_0_15px_rgba(171,201,236,0.2)]
                           flex items-center gap-2"
              >
                {analyzeMutation.isPending ? (
                  <div className="w-4 h-4 border-2 border-[#1E1E20]/30 border-t-[#1E1E20] rounded-full animate-spin" />
                ) : (
                  <span className="material-symbols-outlined text-[18px]">fingerprint</span>
                )}
                {analyzeMutation.isPending ? 'Analyzing...' : 'Find Similar'}
              </button>
            </div>
          </form>

          {/* Results */}
          {analyzeMutation.isSuccess && (
            <div className="mt-6 space-y-4 animate-slide-up relative z-10 border-t border-white/5 pt-6">
              <h3 className="text-sm font-medium text-on-surface-variant flex items-center justify-between">
                <span>Semantic Matches</span>
                <span className="text-xs bg-white/5 border border-white/10 px-2 py-0.5 rounded-full text-on-surface">
                  {analyzeMutation.data.length} found
                </span>
              </h3>

              {analyzeMutation.data.length === 0 ? (
                <div className="bg-surface-container/30 rounded-xl p-8 text-center text-on-surface-variant border border-white/5">
                  No similar prompts found in history.
                </div>
              ) : (
                <div className="space-y-3 max-h-[400px] overflow-y-auto pr-2 custom-scrollbar">
                  {analyzeMutation.data.map((match, idx) => (
                    <div key={idx} className="bg-surface-container/30 p-4 rounded-xl border border-white/5 hover:border-primary/30 transition-colors flex gap-4 group">
                      <div className="flex-shrink-0 flex flex-col items-center justify-center p-3 bg-primary/10 rounded-lg border border-primary/20">
                        <span className="text-xl font-bold text-primary">
                          {(match.similarity * 100).toFixed(0)}%
                        </span>
                        <span className="text-[10px] text-primary/70 font-medium uppercase tracking-wider mt-1">Match</span>
                      </div>
                      <div className="flex-1 min-w-0">
                        <p className="text-sm text-on-surface line-clamp-2 leading-relaxed font-mono">
                          {match.prompt}
                        </p>
                        <div className="flex items-center gap-4 mt-3 text-xs text-on-surface-variant">
                          <span className="flex items-center gap-1.5">
                            <span className="material-symbols-outlined text-[14px]">api</span>
                            {match.endpoint}
                          </span>
                          <span>{new Date(match.timestamp).toLocaleString()}</span>
                          <span className="font-mono bg-white/5 px-1.5 rounded">{match.request_id.split('-')[0]}</span>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>

        {/* Sidebar */}
        <div className="md:col-span-4 flex flex-col gap-6">
          <div className="glass-panel rounded-2xl p-6 flex-1 relative overflow-hidden group">
            <div className="absolute top-0 right-0 w-32 h-32 bg-secondary/5 rounded-full blur-3xl group-hover:bg-secondary/10 transition-colors pointer-events-none"></div>
            
            <div className="flex justify-between items-center mb-6 relative z-10">
              <h3 className="font-headline-md text-lg text-on-surface font-semibold flex items-center gap-2">
                <span className="material-symbols-outlined text-secondary">database</span>
                Knowledge Base
              </h3>
            </div>
            
            <div className="flex items-end gap-3 mb-2 relative z-10">
              <span className="text-4xl font-bold text-on-surface tracking-tight">
                {stats?.total_embeddings?.toLocaleString() || 0}
              </span>
              <span className="text-sm text-on-surface-variant pb-1 uppercase tracking-wider font-medium">prompts</span>
            </div>
            <p className="text-xs text-on-surface-variant leading-relaxed mb-6 relative z-10">
              Total historical requests embedded in the vector database for semantic search.
            </p>

            <div className="space-y-4 relative z-10">
              <div className="p-4 bg-surface-container/30 rounded-xl border border-white/5">
                <div className="flex items-center gap-2 text-sm text-on-surface-variant mb-1">
                  <span className="material-symbols-outlined text-[16px] text-primary">layers</span>
                  Embedding Model
                </div>
                <div className="text-sm text-on-surface font-mono font-medium">text-embedding-3-small</div>
              </div>
            </div>
          </div>

          {/* Trending Tags Cloud Placeholder */}
          <div className="glass-panel rounded-2xl p-6 relative overflow-hidden">
            <h3 className="font-headline-md text-lg text-on-surface font-semibold mb-4 relative z-10">Emerging Entities</h3>
            <div className="flex flex-wrap gap-2 relative z-10">
              <span className="px-3 py-1.5 rounded-full bg-primary/10 text-primary border border-primary/20 font-label-sm text-xs cursor-pointer hover:bg-primary/20 transition-colors">#json-output</span>
              <span className="px-3 py-1.5 rounded-full bg-surface-container text-on-surface-variant border border-white/5 font-label-sm text-xs cursor-pointer hover:border-white/20 transition-colors">#system-prompt</span>
              <span className="px-3 py-1.5 rounded-full bg-error/10 text-error border border-error/20 font-label-sm text-xs cursor-pointer hover:bg-error/20 transition-colors">#jailbreak-attempt</span>
              <span className="px-3 py-1.5 rounded-full bg-surface-container text-on-surface-variant border border-white/5 font-label-sm text-xs cursor-pointer hover:border-white/20 transition-colors">#translation</span>
              <span className="px-3 py-1.5 rounded-full bg-secondary/10 text-secondary border border-secondary/20 font-label-sm text-xs cursor-pointer hover:bg-secondary/20 transition-colors">#creative-writing</span>
              <span className="px-3 py-1.5 rounded-full bg-surface-container text-on-surface-variant border border-white/5 font-label-sm text-xs cursor-pointer hover:border-white/20 transition-colors">#summarization</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
