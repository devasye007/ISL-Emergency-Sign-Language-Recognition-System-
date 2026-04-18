import { GestureAlert } from "../types";
import { memo } from "react";

const GestureCard = memo(function GestureCard({ alert }: { alert: GestureAlert | null }) {
  if (!alert) return (
    <div className="card bg-base-200 shadow-xl border border-white/5 min-h-[280px] h-full">
        <div className="card-body items-center justify-center text-slate-500">
            Waiting for gesture...
        </div>
    </div>
  );

  const colorMap = {
      high: "text-error drop-shadow-[0_0_15px_rgba(255,0,0,0.5)]",
      medium: "text-warning drop-shadow-[0_0_15px_rgba(255,160,0,0.5)]",
      low: "text-info"
  };

  const badgeMap = {
      high: "badge-error",
      medium: "badge-warning",
      low: "badge-info"
  };

  const color = colorMap[alert.severity] ?? colorMap.low;
  const badge = badgeMap[alert.severity] ?? badgeMap.low;

  return (
    <div className="card bg-base-200 shadow-xl border border-white/5 min-h-[280px] h-full relative overflow-hidden">
      <div className="absolute inset-0 bg-gradient-to-br from-base-100 to-base-300 opacity-50 z-0" />
      <div className="card-body relative z-10 flex flex-col items-center justify-center">
        <p className="text-xs font-bold uppercase tracking-[0.3em] text-slate-400 mb-4">Detected Label</p>
        <h1
          className={`text-5xl md:text-6xl font-black capitalize text-center transition-all duration-300 ease-in-out ${color}`}
        >
          {alert?.gesture?.replaceAll("_", " ")}
        </h1>
        <div className="mt-3">
          <span className={`badge ${badge} badge-lg uppercase font-semibold`}>{alert.severity} severity</span>
        </div>
        <div className="mt-6 flex gap-4 w-full">
            <div className="stat bg-base-300/50 rounded-2xl border border-white/5 px-4 py-2 transition-all duration-300">
                <div className="stat-title text-xs">Confidence</div>
                <div className="stat-value text-2xl">{(alert.confidence * 100).toFixed(1)}%</div>
            </div>
            <div className="stat bg-base-300/50 rounded-2xl border border-white/5 px-4 py-2">
                <div className="stat-title text-xs">Severity</div>
                <div className={`stat-value text-2xl uppercase ${alert.severity === 'high' ? 'text-error' : alert.severity === 'medium' ? 'text-warning' : 'text-info'}`}>
                  {alert.severity}
                </div>
            </div>
        </div>
      </div>
    </div>
  );
});

export default GestureCard;
