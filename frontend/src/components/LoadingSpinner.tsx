/**
 * LoadingSpinner — pulsing skeleton and spinner for loading states.
 */

export default function LoadingSpinner({ message = 'Loading data…' }: { message?: string }) {
  return (
    <div className="flex flex-col items-center justify-center py-16 animate-fade-in">
      <div className="relative w-12 h-12 mb-4">
        <div className="absolute inset-0 rounded-full border-2 border-surface-300" />
        <div className="absolute inset-0 rounded-full border-2 border-t-accent-blue border-r-transparent border-b-transparent border-l-transparent animate-spin" />
      </div>
      <p className="text-sm text-gray-500">{message}</p>
    </div>
  );
}

/**
 * ErrorMessage — styled error display.
 */
export function ErrorMessage({ message = 'Failed to load data.' }: { message?: string }) {
  return (
    <div className="flex items-center justify-center py-16 animate-fade-in">
      <div className="glass-card-static p-6 text-center max-w-sm">
        <div className="w-10 h-10 mx-auto mb-3 rounded-full bg-rose-500/15 flex items-center justify-center">
          <span className="text-rose-400 text-lg">!</span>
        </div>
        <p className="text-sm text-gray-400">{message}</p>
        <p className="text-xs text-gray-600 mt-2">Check that the backend is running on port 8000.</p>
      </div>
    </div>
  );
}
