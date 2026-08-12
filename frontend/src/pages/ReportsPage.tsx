import React, { useState } from 'react';
import { useReports, useGenerateReportMutation } from '../hooks/useReports';
import type { Report } from '../api/reports';
import LoadingSpinner from '../components/LoadingSpinner';

export default function ReportsPage() {
  const { data: reports, isLoading } = useReports();
  const generateMutation = useGenerateReportMutation();

  const [isGenerating, setIsGenerating] = useState(false);
  const [reportType, setReportType] = useState<'daily' | 'weekly' | 'monthly'>('daily');
  
  // Default to last 24 hours for Daily
  const [startDate, setStartDate] = useState(() => {
    const d = new Date();
    d.setDate(d.getDate() - 1);
    return d.toISOString().split('T')[0];
  });
  
  const [endDate, setEndDate] = useState(() => {
    return new Date().toISOString().split('T')[0];
  });
  
  const [selectedReport, setSelectedReport] = useState<Report | null>(null);

  const handleGenerate = (e: React.FormEvent) => {
    e.preventDefault();
    generateMutation.mutate({
      report_type: reportType,
      start_date: new Date(startDate).toISOString(),
      end_date: new Date(endDate).toISOString(),
    }, {
      onSuccess: () => {
        setIsGenerating(false);
      }
    });
  };

  return (
    <div className="flex-1 flex flex-col gap-6 animate-fade-in max-w-container-max mx-auto h-full pb-12">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 pb-6 border-b border-white/5">
        <div>
          <h2 className="font-headline-lg text-3xl font-medium text-on-surface mb-2">Executive Reports</h2>
          <p className="font-body-lg text-sm md:text-base text-on-surface-variant">
            AI-generated summaries of your telemetry and performance over time.
          </p>
        </div>
        
        <div className="flex flex-wrap items-center gap-3">
          <button
            onClick={() => setIsGenerating(!isGenerating)}
            className="ai-glow bg-surface-container-high hover:bg-surface-bright border border-white/10 rounded-full px-6 py-2.5 flex items-center gap-2 transition-colors shadow-[0_0_15px_rgba(171,201,236,0.1)]"
          >
            {isGenerating ? (
              <span className="material-symbols-outlined gradient-text text-[18px]">close</span>
            ) : (
              <span className="material-symbols-outlined gradient-text text-[18px]">auto_awesome</span>
            )}
            <span className="font-label-sm text-sm font-semibold gradient-text">
              {isGenerating ? 'Cancel' : 'Generate AI Summary'}
            </span>
          </button>
        </div>
      </div>

      {/* Generation Form */}
      {isGenerating && (
        <div className="glass-panel p-6 animate-slide-up border border-primary/30 rounded-2xl relative overflow-hidden">
          <div className="absolute top-0 right-0 w-64 h-64 bg-primary/5 rounded-full blur-3xl pointer-events-none"></div>
          <h2 className="text-lg font-medium text-on-surface mb-6 relative z-10">Configure New Report</h2>
          <form onSubmit={handleGenerate} className="grid grid-cols-1 md:grid-cols-4 gap-6 items-end relative z-10">
            <div>
              <label className="block text-xs font-medium text-on-surface-variant mb-2 uppercase tracking-wider flex items-center gap-1.5">
                <span className="material-symbols-outlined text-[16px]">description</span> Type
              </label>
              <select
                value={reportType}
                onChange={(e) => setReportType(e.target.value as any)}
                className="w-full bg-surface-container border border-white/10 rounded-xl px-4 py-3 text-sm text-on-surface focus:border-primary/50 outline-none appearance-none"
              >
                <option value="daily">Daily</option>
                <option value="weekly">Weekly</option>
                <option value="monthly">Monthly</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-on-surface-variant mb-2 uppercase tracking-wider flex items-center gap-1.5">
                <span className="material-symbols-outlined text-[16px]">calendar_today</span> Start Date
              </label>
              <input
                type="date"
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
                className="w-full bg-surface-container border border-white/10 rounded-xl px-4 py-3 text-sm text-on-surface focus:border-primary/50 outline-none"
                style={{ colorScheme: 'dark' }}
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-on-surface-variant mb-2 uppercase tracking-wider flex items-center gap-1.5">
                <span className="material-symbols-outlined text-[16px]">calendar_today</span> End Date
              </label>
              <input
                type="date"
                value={endDate}
                onChange={(e) => setEndDate(e.target.value)}
                className="w-full bg-surface-container border border-white/10 rounded-xl px-4 py-3 text-sm text-on-surface focus:border-primary/50 outline-none"
                style={{ colorScheme: 'dark' }}
              />
            </div>
            <button
              type="submit"
              disabled={generateMutation.isPending}
              className="w-full py-3 bg-white hover:bg-white/90 text-[#1E1E20] text-sm font-semibold rounded-xl transition-colors disabled:opacity-50 flex justify-center items-center gap-2"
            >
              {generateMutation.isPending ? (
                <div className="w-4 h-4 border-2 border-[#1E1E20]/30 border-t-[#1E1E20] rounded-full animate-spin" />
              ) : (
                <span className="material-symbols-outlined text-[18px]">check_circle</span>
              )}
              {generateMutation.isPending ? 'Generating...' : 'Generate'}
            </button>
          </form>
          {generateMutation.isError && (
             <p className="text-error text-xs mt-4 relative z-10 p-3 bg-error/10 border border-error/20 rounded-lg inline-block">
               Failed to generate report. Ensure telemetry data exists for this range.
             </p>
          )}
        </div>
      )}

      {/* Main Content Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-8 flex-1">
        
        {/* Reports List */}
        <div className="lg:col-span-1 space-y-4">
          <h3 className="font-headline-md text-lg text-on-surface font-medium mb-4">Historical Reports</h3>
          {isLoading ? (
            <LoadingSpinner />
          ) : reports?.length === 0 ? (
            <div className="bg-surface-container rounded-xl p-8 text-center text-sm text-on-surface-variant border border-white/5">
              No reports generated yet.
            </div>
          ) : (
            <div className="space-y-3">
              {reports?.map(report => (
                <div 
                  key={report.id}
                  onClick={() => setSelectedReport(report)}
                  className={`bg-surface-container/50 p-5 rounded-xl cursor-pointer transition-all border ${selectedReport?.id === report.id ? 'border-primary bg-primary/5' : 'border-white/5 hover:border-white/20'}`}
                >
                  <div className="flex items-center justify-between mb-3">
                    <span className="text-[10px] font-bold uppercase tracking-wider text-primary bg-primary/10 px-2.5 py-1 rounded-full border border-primary/20">
                      {report.report_type}
                    </span>
                    <span className="text-xs text-on-surface-variant flex items-center gap-1">
                      <span className="material-symbols-outlined text-[14px]">history</span>
                      {new Date(report.created_at).toLocaleDateString()}
                    </span>
                  </div>
                  <p className="text-sm text-on-surface font-medium">
                    {new Date(report.start_date).toLocaleDateString()} — {new Date(report.end_date).toLocaleDateString()}
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Selected Report Viewer */}
        <div className="lg:col-span-3 h-full">
          {selectedReport ? (
            <article className="glass-panel rounded-3xl p-8 md:p-12 space-y-10 relative overflow-hidden h-full">
              {/* Subtle background texture/glow inside report */}
              <div className="absolute top-0 right-0 w-96 h-96 bg-primary/5 rounded-full blur-[100px] pointer-events-none -z-10"></div>
              <div className="absolute bottom-0 left-0 w-96 h-96 bg-secondary/5 rounded-full blur-[100px] pointer-events-none -z-10"></div>
              
              {/* Executive Summary Header */}
              <section className="border-b border-white/5 pb-8">
                <div className="flex justify-between items-start mb-6">
                  <div>
                    <h3 className="font-headline-md text-3xl font-semibold text-on-surface mb-2 flex items-center gap-3 capitalize">
                      {selectedReport.report_type} Synthesis
                    </h3>
                    <p className="text-on-surface-variant text-sm">
                      Generated on {new Date(selectedReport.created_at).toLocaleDateString()} • Document ID: {selectedReport.id.split('-')[0].toUpperCase()}
                    </p>
                  </div>
                  <button className="glass-panel rounded-full w-10 h-10 flex items-center justify-center hover:bg-surface-bright transition-colors">
                    <span className="material-symbols-outlined text-on-surface">download</span>
                  </button>
                </div>

                <div className="p-6 rounded-xl bg-gradient-to-r from-primary/5 to-secondary/5 border border-white/5 border-l-2 border-l-primary flex gap-4 mt-6">
                  <span className="material-symbols-outlined text-primary shrink-0">lightbulb</span>
                  <p className="font-body-md text-sm text-on-surface italic leading-relaxed">
                    "AI Summary generated for period {new Date(selectedReport.start_date).toLocaleDateString()} to {new Date(selectedReport.end_date).toLocaleDateString()}."
                  </p>
                </div>
              </section>

              {/* Detailed Analysis */}
              <section className="space-y-6">
                <h3 className="font-headline-md text-2xl font-semibold text-on-surface flex items-center gap-3 mb-6">
                  <span className="w-1.5 h-6 bg-gradient-to-b from-primary to-secondary rounded-full"></span>
                  In-Depth Analysis
                </h3>
                
                <div className="prose prose-invert max-w-none text-on-surface-variant whitespace-pre-wrap leading-loose">
                  {selectedReport.summary_text}
                </div>
              </section>

              <div className="pt-12 border-t border-white/5 text-center mt-auto">
                <p className="font-label-sm text-xs text-on-surface-variant/50 uppercase tracking-widest">End of Report - PromptScope Analytics Engine</p>
              </div>
            </article>
          ) : (
            <div className="glass-panel rounded-3xl p-12 text-center text-on-surface-variant h-full flex flex-col items-center justify-center border border-dashed border-white/10">
              <div className="w-20 h-20 rounded-full bg-surface-container border border-white/5 flex items-center justify-center mb-6">
                <span className="material-symbols-outlined text-4xl opacity-50">description</span>
              </div>
              <p className="text-lg text-on-surface mb-2 font-medium">No Report Selected</p>
              <p className="text-sm max-w-sm">Select a report from the historical list to view its executive summary and insights.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
