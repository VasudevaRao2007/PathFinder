import { Loader2 } from "lucide-react";

export default function Loading({ message = "Loading...", fullScreen = false }) {
  const wrapperClass = fullScreen
    ? "flex min-h-[60vh] flex-col items-center justify-center gap-3 p-8"
    : "flex flex-col items-center justify-center gap-3 rounded-2xl border border-slate-200 bg-white p-8 shadow-sm";

  return (
    <div className={wrapperClass} role="status" aria-live="polite">
      <Loader2 className="h-8 w-8 animate-spin text-tealbrand-600" />
      <p className="text-sm font-medium text-slate-600">{message}</p>
    </div>
  );
}
