import { useState } from 'react';
import { useRequests } from '../hooks/useRequests';
import DataTable, { type Column } from '../components/DataTable';
import LoadingSpinner, { ErrorMessage } from '../components/LoadingSpinner';
import type { RequestOut } from '../api/requests';

export default function RequestsPage() {
  const [page, setPage] = useState(1);
  const [provider, setProvider] = useState('');
  const [model, setModel] = useState('');
  const [status, setStatus] = useState('');
  const [expandedId, setExpandedId] = useState<string | null>(null);

  const pageSize = 15;

  const params = {
    page,
    page_size: pageSize,
    ...(provider && { provider }),
    ...(model && { model }),
    ...(status && { status }),
  };

  const { data, isLoading, isError } = useRequests(params);

  const columns: Column<RequestOut>[] = [
    {
      key: 'timestamp',
      header: 'Timestamp',
      render: (r) => (
        <span className="text-on-surface-variant whitespace-nowrap">
          {new Date(r.timestamp).toLocaleString()}
        </span>
      ),
    },
    {
      key: 'prompt',
      header: 'Prompt Snippet',
      render: (r) => (
        <div className="font-mono text-xs truncate max-w-xs text-primary/80">
          "{r.prompt.substring(0, 50)}{r.prompt.length > 50 ? '...' : ''}"
        </div>
      ),
      className: 'w-1/3'
    },
    {
      key: 'model',
      header: 'Model',
      render: (r) => (
        <span className="inline-flex items-center gap-1.5 bg-white/5 px-2 py-1 rounded-md border border-white/5">
          <span className="material-symbols-outlined text-[14px]">smart_toy</span> {r.model}
        </span>
      ),
    },
    {
      key: 'total_tokens',
      header: 'Tokens',
      render: (r) => <span className="font-mono text-right w-full block">{r.total_tokens.toLocaleString()}</span>,
      className: 'text-right'
    },
    {
      key: 'estimated_cost',
      header: 'Cost',
      render: (r) => (
        <span className="font-mono text-right w-full block">
          ${r.estimated_cost.toFixed(4)}
        </span>
      ),
      className: 'text-right'
    },
    {
      key: 'latency_ms',
      header: 'Latency',
      render: (r) => (
        <span className={`font-mono text-right w-full block ${r.latency_ms > 1000 ? 'text-tertiary' : ''}`}>
          {r.latency_ms.toFixed(0)}ms
        </span>
      ),
      className: 'text-right'
    },
    {
      key: 'status',
      header: 'Status',
      render: (r) => (
        <div className="text-center">
          {r.status === 'SUCCESS' ? (
            <span className="inline-flex items-center justify-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-[#4CAF50]/10 text-[#81C784]">Success</span>
          ) : (
            <span className="inline-flex items-center justify-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-[#F44336]/10 text-[#E57373]">Error</span>
          )}
        </div>
      ),
      className: 'text-center'
    }
  ];

  const expandedRow = data?.items.find((r) => r.id === expandedId);

  return (
    <div className="flex-1 flex flex-col gap-6 relative animate-fade-in max-w-container-max mx-auto h-full">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <h2 className="font-headline-lg text-headline-lg-mobile md:text-headline-lg text-on-surface mb-2">Requests Logs</h2>
          <p className="font-body-lg text-sm md:text-base text-on-surface-variant max-w-2xl">
            Monitor real-time telemetry, model performance, and prompt efficacy across your infrastructure.
          </p>
        </div>
      </div>

      {/* Filters Bar */}
      <div className="flex flex-wrap items-center gap-3 bg-surface-container/50 p-4 rounded-xl border border-white/5">
        <div className="relative min-w-[200px] flex-1 max-w-md">
          <span className="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-on-surface-variant text-sm">filter_alt</span>
          <input 
            className="w-full bg-surface border border-white/5 rounded-full py-2 pl-9 pr-4 text-sm text-on-surface focus:outline-none focus:border-primary/50 transition-all placeholder:text-on-surface-variant" 
            placeholder="Search by prompt (placeholder)..." 
            type="text"
            disabled
          />
        </div>
        <div className="h-6 w-px bg-white/10 hidden sm:block mx-2"></div>
        
        {/* Dropdowns mapped to our state */}
        <div className="relative flex-shrink-0">
          <select 
            value={provider}
            onChange={(e) => { setProvider(e.target.value); setPage(1); }}
            className="appearance-none flex items-center gap-2 bg-surface hover:bg-surface-bright border border-white/10 rounded-full pl-4 pr-10 py-2 text-sm text-on-surface transition-colors outline-none focus:border-primary/50"
          >
            <option value="">All Providers</option>
            <option value="OpenAI">OpenAI</option>
            <option value="Anthropic">Anthropic</option>
            <option value="Google">Google</option>
          </select>
          <span className="material-symbols-outlined text-sm text-on-surface-variant absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none">expand_more</span>
        </div>
        
        <div className="relative flex-shrink-0">
          <select 
            value={status}
            onChange={(e) => { setStatus(e.target.value); setPage(1); }}
            className="appearance-none flex items-center gap-2 bg-surface hover:bg-surface-bright border border-white/10 rounded-full pl-4 pr-10 py-2 text-sm text-on-surface transition-colors outline-none focus:border-primary/50"
          >
            <option value="">All Status</option>
            <option value="SUCCESS">Success</option>
            <option value="ERROR">Error</option>
          </select>
          <span className="material-symbols-outlined text-sm text-on-surface-variant absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none">expand_more</span>
        </div>
        
        {(provider || model || status) && (
          <button
            onClick={() => { setProvider(''); setModel(''); setStatus(''); setPage(1); }}
            className="px-3 py-1.5 rounded-full text-xs font-medium text-on-surface-variant hover:text-on-surface transition-all"
          >
            Clear
          </button>
        )}
      </div>

      {/* Table */}
      {isLoading ? (
        <LoadingSpinner />
      ) : isError || !data ? (
        <ErrorMessage />
      ) : (
        <DataTable
          columns={columns}
          data={data.items}
          page={data.page}
          pageSize={data.page_size}
          total={data.total}
          onPageChange={setPage}
          onRowClick={(r) => setExpandedId(expandedId === r.id ? null : r.id)}
          emptyMessage="No requests match the current filters."
        />
      )}

      {/* Detail Drawer (Glassmorphism Overlay) */}
      {expandedRow && (
        <>
          <div className="fixed inset-0 bg-background/20 backdrop-blur-sm z-40 transition-opacity" onClick={() => setExpandedId(null)}></div>
          <div className="fixed top-0 right-0 h-full w-full sm:w-[600px] max-w-2xl glass-panel z-50 flex flex-col shadow-2xl animate-fade-in border-l border-white/5">
            {/* Drawer Header */}
            <div className="flex items-center justify-between p-6 border-b border-white/5 shrink-0">
              <div className="flex items-center gap-4">
                <h3 className="font-headline-md text-xl text-on-surface">Request Details</h3>
                {expandedRow.status === 'SUCCESS' ? (
                  <span className="inline-flex items-center justify-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-[#4CAF50]/10 text-[#81C784]">Success</span>
                ) : (
                  <span className="inline-flex items-center justify-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-[#F44336]/10 text-[#E57373]">Error</span>
                )}
              </div>
              <button className="text-on-surface-variant hover:text-on-surface transition-colors p-2 rounded-full hover:bg-white/5" onClick={() => setExpandedId(null)}>
                <span className="material-symbols-outlined">close</span>
              </button>
            </div>
            
            {/* Drawer Content (Scrollable) */}
            <div className="flex-1 overflow-y-auto p-6 flex flex-col gap-8">
              {/* Metadata Grid */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 bg-surface-container/30 p-4 rounded-xl border border-white/5">
                <div>
                  <div className="text-xs text-on-surface-variant mb-1 uppercase tracking-wider">Model</div>
                  <div className="font-medium text-sm">{expandedRow.model}</div>
                </div>
                <div>
                  <div className="text-xs text-on-surface-variant mb-1 uppercase tracking-wider">Latency</div>
                  <div className="font-medium text-sm">{expandedRow.latency_ms.toFixed(0)}ms</div>
                </div>
                <div>
                  <div className="text-xs text-on-surface-variant mb-1 uppercase tracking-wider">Tokens</div>
                  <div className="font-medium text-sm">{expandedRow.total_tokens.toLocaleString()}</div>
                </div>
                <div>
                  <div className="text-xs text-on-surface-variant mb-1 uppercase tracking-wider">Cost</div>
                  <div className="font-medium text-sm">${expandedRow.estimated_cost.toFixed(4)}</div>
                </div>
              </div>
              
              {/* Prompt Section */}
              <div className="flex flex-col gap-3">
                <div className="flex items-center justify-between">
                  <h4 className="font-medium text-primary flex items-center gap-2">
                    <span className="material-symbols-outlined text-sm">input</span> Prompt Payload
                  </h4>
                  <button className="text-xs flex items-center gap-1 text-on-surface-variant hover:text-on-surface transition-colors" onClick={() => navigator.clipboard.writeText(expandedRow.prompt)}>
                    <span className="material-symbols-outlined text-xs">content_copy</span> Copy
                  </button>
                </div>
                <div className="bg-surface-container-lowest p-4 rounded-xl border border-white/5 font-mono text-sm text-on-surface-variant whitespace-pre-wrap leading-relaxed max-h-[300px] overflow-y-auto">
                  {expandedRow.prompt}
                </div>
              </div>

              {/* Response Section */}
              <div className="flex flex-col gap-3">
                <div className="flex items-center justify-between">
                  <h4 className="font-medium text-tertiary flex items-center gap-2">
                    <span className="material-symbols-outlined text-sm">output</span> Model Response
                  </h4>
                  <button className="text-xs flex items-center gap-1 text-on-surface-variant hover:text-on-surface transition-colors" onClick={() => navigator.clipboard.writeText(expandedRow.response || '')}>
                    <span className="material-symbols-outlined text-xs">content_copy</span> Copy
                  </button>
                </div>
                <div className="bg-surface-container-lowest p-4 rounded-xl border border-white/5 font-mono text-sm text-on-surface-variant whitespace-pre-wrap leading-relaxed max-h-[300px] overflow-y-auto">
                  {expandedRow.response || 'No response data'}
                </div>
              </div>

              {/* Error Section */}
              {expandedRow.error_message && (
                <div className="flex flex-col gap-3">
                  <div className="flex items-center justify-between">
                    <h4 className="font-medium text-error flex items-center gap-2">
                      <span className="material-symbols-outlined text-sm">error</span> Error Message
                    </h4>
                  </div>
                  <div className="bg-error/10 p-4 rounded-xl border border-error/20 font-mono text-sm text-error whitespace-pre-wrap leading-relaxed">
                    {expandedRow.error_message}
                  </div>
                </div>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
