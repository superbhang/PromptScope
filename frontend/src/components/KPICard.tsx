/**
 * KPICard — reusable stat card for dashboard metrics matching the Stitch design.
 */

import { type ReactNode } from 'react';

interface KPICardProps {
  title: string;
  value: string | number;
  icon?: string; // use material symbols string instead of react component
  iconColorClass?: string; // e.g. 'text-primary'
  trendValue?: string; // e.g. '12.5%'
  trendLabel?: string; // e.g. 'vs last period'
  trendDirection?: 'up' | 'down' | 'stable';
  gradientClass?: string; // e.g. 'from-primary'
  className?: string;
  children?: ReactNode; // For the sparkline if any
}

export default function KPICard({
  title,
  value,
  icon,
  iconColorClass = 'text-primary',
  trendValue,
  trendLabel,
  trendDirection,
  gradientClass = 'from-primary',
  className = '',
  children
}: KPICardProps) {
  
  let trendColor = 'bg-surface-variant text-on-surface-variant';
  let trendIcon = 'horizontal_rule';
  if (trendDirection === 'up') {
    trendColor = 'bg-[#4CAF50]/10 text-[#81C784]';
    trendIcon = 'trending_up';
  } else if (trendDirection === 'down') {
    trendColor = 'bg-[#4CAF50]/10 text-[#81C784]'; // can be red or green based on metric context, assuming green for now
    trendIcon = 'trending_down';
  }

  return (
    <div className={`glass-panel rounded-2xl p-6 relative overflow-hidden group hover:-translate-y-1 transition-transform duration-300 ${className}`}>
      <div className={`absolute top-0 left-0 w-full h-1 bg-gradient-to-r ${gradientClass} to-transparent opacity-50`}></div>
      <div className="flex justify-between items-start mb-4">
        <p className="font-label-sm text-xs text-on-surface-variant uppercase tracking-wider">{title}</p>
        {icon && <span className={`material-symbols-outlined ${iconColorClass}`}>{icon}</span>}
      </div>
      <h3 className="font-kpi-display text-4xl text-on-surface mb-2 font-semibold tracking-tight">{value}</h3>
      
      {(trendValue || trendLabel) && (
        <div className="flex items-center gap-2 z-10 relative">
          {trendValue && (
            <span className={`px-2 py-0.5 rounded-full text-xs font-medium flex items-center gap-1 ${trendColor}`}>
              <span className="material-symbols-outlined text-[12px]">{trendIcon}</span> {trendValue}
            </span>
          )}
          {trendLabel && (
            <span className="text-xs text-on-surface-variant">{trendLabel}</span>
          )}
        </div>
      )}
      
      {children && (
        <div className="absolute bottom-0 left-0 w-full h-12 opacity-30 pointer-events-none">
          {children}
        </div>
      )}
    </div>
  );
}
