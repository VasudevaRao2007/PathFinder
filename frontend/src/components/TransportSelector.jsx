export default function TransportSelector({ selectedMode, onSelectMode, availableModes }) {
  const modes = ["all", ...(availableModes || ["flight", "train", "bus"])];

  return (
    <div className="flex flex-wrap items-center gap-2">
      <span className="text-xs font-semibold uppercase text-slate-500">Filter mode:</span>
      {modes.map((mode) => (
        <button
          key={mode}
          type="button"
          onClick={() => onSelectMode(mode)}
          className={`rounded-xl border px-3.5 py-1.5 text-xs font-semibold capitalize transition ${
            selectedMode === mode
              ? "border-navy-800 bg-navy-800 text-white"
              : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
          }`}
        >
          {mode}
        </button>
      ))}
    </div>
  );
}
