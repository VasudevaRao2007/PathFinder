import { AlertCircle, RefreshCw } from "lucide-react";

export default function ErrorMessage({
  title = "Something went wrong",
  message,
  fieldErrors = null,
  onRetry = null,
}) {
  if (!message) return null;

  const entries = fieldErrors ? Object.entries(fieldErrors) : [];

  return (
    <div
      className="rounded-2xl border border-red-200 bg-red-50/90 p-4 text-red-900"
      role="alert"
    >
      <div className="flex items-start gap-3">
        <AlertCircle className="mt-0.5 h-5 w-5 shrink-0 text-red-600" />
        <div className="flex-1 text-sm">
          <p className="font-semibold">{title}</p>
          <p className="mt-1 text-red-800">{message}</p>
          {entries.length > 0 && (
            <ul className="mt-2 list-disc space-y-1 pl-5 text-xs text-red-700">
              {entries.map(([field, err]) => (
                <li key={field}>
                  <span className="font-medium">{field}:</span> {err}
                </li>
              ))}
            </ul>
          )}
          {onRetry && (
            <button
              type="button"
              onClick={onRetry}
              className="mt-3 inline-flex items-center gap-1.5 rounded-lg bg-red-600 px-3 py-1.5 text-xs font-semibold text-white transition hover:bg-red-700"
            >
              <RefreshCw className="h-3.5 w-3.5" />
              Try again
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
