const CATEGORY_STYLES = {
  call_ambulance: "bg-rose-500/15 text-rose-300",
  call_police: "bg-blue-500/15 text-blue-300",
  fire_emergency: "bg-orange-500/15 text-orange-300",
  i_am_in_pain: "bg-fuchsia-500/15 text-fuchsia-300",
  i_need_water: "bg-cyan-500/15 text-cyan-300",
  please_help_me: "bg-emerald-500/15 text-emerald-300",
  women_help: "bg-pink-500/15 text-pink-300",
};

function formatLabel(label) {
  return label.replaceAll("_", " ").replace(/\b\w/g, (char) => char.toUpperCase());
}

export default function DetectionLog({ detections }) {
  return (
    <div className="rounded-3xl border border-white/10 bg-white/5 p-6 shadow-panel backdrop-blur">
      <div className="mb-4 flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold text-white">Detection Log</h2>
          <p className="text-sm text-slate-400">Most recent confirmed detections</p>
        </div>
        <span className="text-sm text-slate-500">{detections.length}/20</span>
      </div>

      <div className="max-h-[22rem] space-y-3 overflow-y-auto pr-1">
        {detections.length === 0 && <p className="text-sm text-slate-500">No confirmed detections yet.</p>}

        {detections.map((entry, index) => (
          <div key={`${entry.timestamp}-${index}`} className="grid grid-cols-[1fr_auto] items-center gap-3 rounded-2xl border border-white/8 bg-slate-950/60 p-4">
            <div className="min-w-0">
              <p className="truncate text-sm text-slate-400">{new Date(entry.timestamp).toLocaleString()}</p>
              <div className={`mt-2 inline-flex rounded-full px-3 py-1 text-xs font-medium ${CATEGORY_STYLES[entry.label] || "bg-white/10 text-slate-200"}`}>
                {formatLabel(entry.label)}
              </div>
            </div>
            <div className="text-right">
              <p className="text-xs uppercase tracking-[0.2em] text-slate-500">Confidence</p>
              <p className="text-lg font-semibold text-white">{(entry.confidence * 100).toFixed(1)}%</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
