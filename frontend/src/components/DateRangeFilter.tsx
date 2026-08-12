/**
 * DateRangeFilter — date start/end inputs for analytics filtering.
 */

interface DateRangeFilterProps {
  dateStart: string;
  dateEnd: string;
  onDateStartChange: (value: string) => void;
  onDateEndChange: (value: string) => void;
  onClear: () => void;
}

export default function DateRangeFilter({
  dateStart,
  dateEnd,
  onDateStartChange,
  onDateEndChange,
  onClear,
}: DateRangeFilterProps) {
  const hasFilter = dateStart || dateEnd;

  return (
    <div className="flex items-center gap-3 flex-wrap">
      <div className="flex items-center gap-2">
        <label className="text-xs text-gray-500 font-medium uppercase tracking-wider">From</label>
        <input
          type="date"
          value={dateStart}
          onChange={(e) => onDateStartChange(e.target.value)}
          className="
            bg-surface-200 border border-white/[0.06] rounded-lg px-3 py-1.5
            text-sm text-gray-300 outline-none
            focus:border-accent-blue/40 focus:ring-1 focus:ring-accent-blue/20
            transition-all duration-200
            [color-scheme:dark]
          "
        />
      </div>
      <div className="flex items-center gap-2">
        <label className="text-xs text-gray-500 font-medium uppercase tracking-wider">To</label>
        <input
          type="date"
          value={dateEnd}
          onChange={(e) => onDateEndChange(e.target.value)}
          className="
            bg-surface-200 border border-white/[0.06] rounded-lg px-3 py-1.5
            text-sm text-gray-300 outline-none
            focus:border-accent-blue/40 focus:ring-1 focus:ring-accent-blue/20
            transition-all duration-200
            [color-scheme:dark]
          "
        />
      </div>
      {hasFilter && (
        <button
          onClick={onClear}
          className="
            px-3 py-1.5 rounded-lg text-xs font-medium
            bg-surface-300 text-gray-400 hover:text-gray-200
            transition-all duration-200 hover:bg-surface-200
          "
        >
          Clear
        </button>
      )}
    </div>
  );
}
