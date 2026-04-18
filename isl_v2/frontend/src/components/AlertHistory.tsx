import { memo } from "react";
import { GestureAlert } from "../types";

const AlertHistory = memo(function AlertHistory({ history }: { history: GestureAlert[] }) {
    return (
        <div className="card bg-base-200 shadow-xl border border-white/5 min-h-[200px]">
            <div className="card-body p-4 overflow-hidden flex flex-col max-h-[360px]">
                <h2 className="card-title text-sm uppercase tracking-widest text-slate-400 mb-3 shrink-0">
                    Recent Timeline
                </h2>
                <div className="overflow-y-auto pr-1 flex-1 space-y-2 scrollbar-thin">
                    {(!history || history.length === 0) && (
                        <p className="text-sm text-slate-500 text-center pt-8">No alerts recorded yet.</p>
                    )}
                    {history?.map((h, i) => (
                        <div
                            key={`${h.timestamp}-${i}`}
                            className="flex items-center gap-3 bg-base-300/50 p-3 rounded-xl border border-white/5 transition-all duration-200 hover:border-white/10"
                        >
                            <div className={`w-2 h-2 rounded-full shrink-0 ${
                                h.severity === 'high'
                                    ? 'bg-error shadow-[0_0_8px_red]'
                                    : h.severity === 'medium'
                                    ? 'bg-warning'
                                    : 'bg-info'
                            }`} />
                            <div className="flex-1 min-w-0">
                                <p className="text-sm font-semibold text-white truncate">{h?.sentence}</p>
                                <p className="text-xs text-slate-500 uppercase tracking-wider mt-0.5">
                                    {h?.gesture?.replaceAll('_', ' ')} • {((h?.confidence ?? 0) * 100).toFixed(0)}%
                                </p>
                            </div>
                            <div className="text-xs font-mono text-slate-500 shrink-0">
                                {new Date(h.timestamp).toLocaleTimeString([], { hour12: false })}
                            </div>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    );
});

export default AlertHistory;
