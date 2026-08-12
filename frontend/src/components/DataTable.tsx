/**
 * DataTable — reusable dark-themed table with pagination matching Stitch design.
 *
 * Accepts generic column definitions and row data. Supports optional
 * pagination controls and row-click callbacks.
 */

export interface Column<T> {
  key: string;
  header: string;
  render: (row: T) => React.ReactNode;
  className?: string;
}

interface DataTableProps<T> {
  columns: Column<T>[];
  data: T[];
  /** Pagination state — omit to hide pagination controls. */
  page?: number;
  pageSize?: number;
  total?: number;
  onPageChange?: (page: number) => void;
  onRowClick?: (row: T) => void;
  emptyMessage?: string;
}

export default function DataTable<T>({
  columns,
  data,
  page,
  pageSize,
  total,
  onPageChange,
  onRowClick,
  emptyMessage = 'No data available.',
}: DataTableProps<T>) {
  const totalPages =
    page !== undefined && pageSize && total ? Math.ceil(total / pageSize) : 0;

  return (
    <div className="bg-surface rounded-2xl border border-white/5 overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="border-b border-white/5 bg-surface-container-lowest/50 text-on-surface-variant text-xs font-label-sm uppercase tracking-wider">
              {columns.map((col) => (
                <th
                  key={col.key}
                  className={`p-4 font-medium ${col.className ?? ''}`}
                >
                  {col.header}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="text-sm font-body-md text-on-surface">
            {data.length === 0 ? (
              <tr>
                <td
                  colSpan={columns.length}
                  className="p-8 text-center text-on-surface-variant"
                >
                  {emptyMessage}
                </td>
              </tr>
            ) : (
              data.map((row, idx) => (
                <tr
                  key={idx}
                  onClick={() => onRowClick?.(row)}
                  className={`
                    border-b border-white/5 transition-colors duration-150
                    hover:bg-surface-container-lowest/50
                    ${onRowClick ? 'cursor-pointer' : ''}
                  `}
                >
                  {columns.map((col) => (
                    <td
                      key={col.key}
                      className={`p-4 whitespace-nowrap ${col.className ?? ''}`}
                    >
                      {col.render(row)}
                    </td>
                  ))}
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* Pagination */}
      {page !== undefined && totalPages > 0 && onPageChange && (
        <div className="border-t border-white/5 bg-surface-container-lowest/50 p-4 flex items-center justify-between text-sm text-on-surface-variant">
          <div>
            Page {page} of {totalPages} · {total} entries
          </div>
          <div className="flex gap-2">
            <button
              onClick={() => onPageChange(page - 1)}
              disabled={page <= 1}
              className="p-1 rounded hover:bg-white/5 transition-colors disabled:opacity-50 flex items-center justify-center"
            >
              <span className="material-symbols-outlined text-sm">chevron_left</span>
            </button>
            <button
              onClick={() => onPageChange(page + 1)}
              disabled={page >= totalPages}
              className="p-1 rounded hover:bg-white/5 transition-colors disabled:opacity-50 flex items-center justify-center"
            >
              <span className="material-symbols-outlined text-sm">chevron_right</span>
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
