import { NavLink, Outlet, useLocation } from 'react-router-dom';

const NAV_ITEMS = [
  { to: '/', label: 'Overview', icon: 'monitoring' },
  { to: '/cost', label: 'Cost Analytics', icon: 'query_stats' },
  { to: '/providers', label: 'Providers', icon: 'memory' },
  { to: '/requests', label: 'Requests', icon: 'receipt_long' },
  { to: '/advisor', label: 'AI Advisor', icon: 'lightbulb' },
  { to: '/intelligence', label: 'Prompt Intelligence', icon: 'psychology' },
  { to: '/quality', label: 'Quality Evaluation', icon: 'verified_user' },
  { to: '/reports', label: 'Reports', icon: 'description' },
  { to: '/playground', label: 'Playground', icon: 'chat' },
];

export default function Layout() {
  const location = useLocation();

  const getPageTitle = () => {
    const item = NAV_ITEMS.find(n => n.to === location.pathname || (n.to !== '/' && location.pathname.startsWith(n.to)));
    return item ? item.label : 'Dashboard';
  };

  return (
    <div className="bg-background text-on-background min-h-screen flex selection:bg-primary/30 selection:text-primary overflow-hidden">
      
      {/* ── Sidebar ─────────────────────────────────────────────────── */}
      <aside className="fixed left-0 top-0 h-full w-sidebar-width transition-all duration-300 border-r border-white/5 bg-surface dark:bg-surface hidden md:flex flex-col py-6 z-50">
        
        {/* Header */}
        <div className="px-6 mb-8 flex items-center gap-4">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary to-secondary flex items-center justify-center shadow-[0_0_20px_rgba(171,201,236,0.3)]">
            <span className="material-symbols-outlined text-background font-bold">visibility</span>
          </div>
          <div>
            <h1 className="font-headline-md text-xl font-bold text-on-surface dark:text-on-surface tracking-tight">Observatory</h1>
            <p className="font-label-sm text-xs text-on-surface-variant uppercase opacity-70 mt-0.5">Enterprise Intelligence</p>
          </div>
        </div>

        {/* Navigation Tabs */}
        <nav className="flex-1 flex flex-col gap-2 overflow-y-auto">
          {NAV_ITEMS.map(({ to, label, icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                isActive
                  ? "flex items-center gap-4 bg-gradient-to-r from-primary/20 to-secondary/20 text-primary dark:text-primary rounded-full px-4 py-3 mx-2 border border-white/10 scale-[0.98] transition-transform"
                  : "flex items-center gap-4 text-on-surface-variant dark:text-on-surface-variant px-4 py-3 mx-2 rounded-full hover:bg-surface-container dark:hover:bg-surface-container-high transition-colors group"
              }
            >
              {({ isActive }) => (
                <>
                  <span 
                    className={`material-symbols-outlined ${isActive ? '' : 'group-hover:text-primary transition-colors'}`} 
                    style={isActive ? { fontVariationSettings: "'FILL' 1" } : {}}
                  >
                    {icon}
                  </span>
                  <span className="font-body-md text-sm font-medium">{label}</span>
                </>
              )}
            </NavLink>
          ))}
        </nav>

        {/* CTA & Footer */}
        <div className="px-4 mt-auto flex flex-col gap-4 pt-4">
          <button className="w-full bg-gradient-to-r from-primary to-secondary text-background font-body-md text-sm font-medium py-3 rounded-full hover:opacity-90 transition-opacity flex items-center justify-center gap-2 shadow-[0_0_15px_rgba(171,201,236,0.2)]">
            <span className="material-symbols-outlined text-sm">workspace_premium</span>
            Upgrade to Pro
          </button>
          <div className="flex flex-col gap-1 border-t border-white/5 pt-4">
            <a className="flex items-center gap-4 text-on-surface-variant dark:text-on-surface-variant px-4 py-2 rounded-lg hover:text-on-surface transition-colors" href="#">
              <span className="material-symbols-outlined text-[20px]">help_outline</span>
              <span className="font-body-md text-[13px]">Support</span>
            </a>
          </div>
        </div>
      </aside>

      {/* ── Main Content Canvas ─────────────────────────────────────── */}
      <main className="flex-1 w-full md:ml-sidebar-width h-screen flex flex-col relative overflow-hidden">
        
        {/* Ambient Background Glow */}
        <div className="absolute top-0 left-1/4 w-[800px] h-[400px] bg-primary/5 rounded-full blur-[120px] pointer-events-none -z-10"></div>
        <div className="absolute bottom-1/4 right-0 w-[600px] h-[600px] bg-secondary/5 rounded-full blur-[150px] pointer-events-none -z-10"></div>

        {/* TopNavBar */}
        <header className="sticky top-0 w-full z-40 bg-background/80 dark:bg-background/80 backdrop-blur-xl border-b border-white/5 flex justify-between items-center h-16 px-gutter flex-shrink-0">
          <div className="flex items-center gap-4">
            <button className="md:hidden text-on-surface">
              <span className="material-symbols-outlined">menu</span>
            </button>
            <h2 className="font-headline-md text-xl font-medium text-on-surface flex items-center gap-2">
              <span>{getPageTitle()}</span>
            </h2>
          </div>
          <div className="flex items-center gap-4">
            <div className="hidden md:flex items-center bg-surface-container rounded-full px-4 py-1.5 border border-white/5">
              <span className="material-symbols-outlined text-on-surface-variant text-[18px] mr-2">calendar_today</span>
              <span className="font-body-md text-on-surface-variant text-sm">Last 30 Days</span>
              <span className="material-symbols-outlined text-on-surface-variant text-[18px] ml-2">arrow_drop_down</span>
            </div>
            <button className="w-10 h-10 rounded-full flex items-center justify-center hover:bg-surface-container transition-colors relative">
              <span className="material-symbols-outlined text-on-surface-variant">notifications</span>
              <span className="absolute top-2 right-2 w-2 h-2 bg-error rounded-full"></span>
            </button>
            <div className="w-8 h-8 rounded-full bg-gradient-to-r from-primary to-secondary flex items-center justify-center text-background font-bold text-sm ml-2 cursor-pointer ring-2 ring-primary/20">
              JD
            </div>
          </div>
        </header>

        {/* Scrollable Page Content */}
        <div className="flex-1 overflow-y-auto px-4 md:px-gutter py-8 relative z-0">
          <Outlet />
        </div>

      </main>
    </div>
  );
}
