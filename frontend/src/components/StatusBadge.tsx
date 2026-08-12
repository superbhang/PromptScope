/**
 * StatusBadge — colored pill for SUCCESS / ERROR status.
 */

interface StatusBadgeProps {
  status: string;
}

export default function StatusBadge({ status }: StatusBadgeProps) {
  const isSuccess = status.toUpperCase() === 'SUCCESS';

  return (
    <span
      className={`
        inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold
        ${
          isSuccess
            ? 'bg-emerald-500/15 text-emerald-400 border border-emerald-500/20'
            : 'bg-rose-500/15 text-rose-400 border border-rose-500/20'
        }
      `}
    >
      <span
        className={`w-1.5 h-1.5 rounded-full ${
          isSuccess ? 'bg-emerald-400' : 'bg-rose-400'
        }`}
      />
      {status}
    </span>
  );
}
