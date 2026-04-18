function formatLabel(label) {
  if (!label) {
    return "Waiting...";
  }
  return label.replaceAll("_", " ").replace(/\b\w/g, (char) => char.toUpperCase());
}

export default function PredictionDisplay({ prediction, translatedMessage }) {
  const topLabel = prediction?.label;
  const confidence = prediction?.confidence ?? 0;
  const derivedTop3 = prediction?.top3 && Array.isArray(prediction.top3) ? prediction.top3 : [];

  return (
    <div className="rounded-3xl border border-white/10 bg-white/5 p-6 shadow-panel backdrop-blur">
      <p className="text-sm uppercase tracking-[0.35em] text-emergency/80">Current Detection</p>
      <div className="mt-4 flex items-start justify-between gap-4">
        <div>
          <h2 className="text-4xl font-semibold tracking-tight text-white">{formatLabel(topLabel)}</h2>
          <p className="mt-3 max-w-xl text-base text-slate-300">{translatedMessage}</p>
        </div>
        <div className="rounded-2xl border border-emerald-500/30 bg-emerald-500/10 px-4 py-3 text-right">
          <p className="text-xs uppercase tracking-[0.2em] text-emerald-300">Confidence</p>
          <p className="text-2xl font-semibold text-emerald-200">{(confidence * 100).toFixed(1)}%</p>
        </div>
      </div>

      {prediction?.helpline && (
        <div className="mt-6 rounded-2xl border border-emergency/30 bg-emergency/10 px-4 py-3 text-emergency animate-pulseSoft">
          Emergency helpline: <span className="font-semibold">{prediction.helpline}</span>
        </div>
      )}

      <div className="mt-6 space-y-4">
        {(derivedTop3.length ? derivedTop3 : [{ label: "waiting", confidence: 0 }]).slice(0, 3).map((item, index) => (
          <div key={`${item.label}-${index}`}>
            <div className="mb-2 flex items-center justify-between text-sm text-slate-300">
              <span>{formatLabel(item.label)}</span>
              <span>{(item.confidence * 100).toFixed(1)}%</span>
            </div>
            <div className="h-3 overflow-hidden rounded-full bg-slate-800">
              <div
                className="h-full rounded-full bg-gradient-to-r from-emergency to-orange-400 transition-all duration-500 ease-out"
                style={{ width: `${Math.max(6, item.confidence * 100)}%` }}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
