import { memo } from "react";

interface Props {
  fusion?: {
    emotion: string;
    emotion_confidence: number;
    fused_confidence: number;
    severity: string;
    flags: string[];
    notes: string[];
    emotion_scores?: Record<string, number>;
  };
}

const EmotionPanel = memo(function EmotionPanel({ fusion }: Props) {
  if (!fusion) return null;

  const isCritical = fusion.severity === "CRITICAL";
  const fusedPercent = Math.round(fusion.fused_confidence * 100);
  
  // Gauge color based on confidence
  const getGaugeColor = (conf: number) => {
    if (conf < 0.5) return "text-success";
    if (conf < 0.75) return "text-warning";
    return "text-error";
  };

  const gaugeColorClass = getGaugeColor(fusion.fused_confidence);

  return (
    <div className={`card bg-slate-900 border ${isCritical ? 'border-error/40' : 'border-white/10'} shadow-xl overflow-hidden`}>
      <div className="card-body p-5">
        <div className="flex items-start justify-between mb-4">
          <div>
            <h3 className="font-bold text-slate-400 text-xs uppercase tracking-widest mb-1">Signal Fusion Analysis</h3>
            <div className={`badge ${isCritical ? 'badge-error animate-pulse' : 'badge-primary'} font-bold`}>
              {fusion.severity} SEVERITY
            </div>
          </div>
          
          {/* Fused Confidence Circular Gauge */}
          <div className="flex flex-col items-center">
            <div className={`radial-progress ${gaugeColorClass} font-bold text-xs`} style={{"--value": fusedPercent, "--size": "3.5rem", "--thickness": "4px"} as any} role="progressbar">
              {fusedPercent}%
            </div>
            <span className="text-[10px] text-slate-500 mt-1 uppercase">Fused Force</span>
          </div>
        </div>

        {/* Emotion Detail */}
        <div className="grid grid-cols-2 gap-4 mb-4">
          <div className="p-3 bg-slate-950/50 rounded-xl border border-white/5">
            <span className="text-[10px] text-slate-500 uppercase block mb-1">Detected Emotion</span>
            <span className="text-lg font-bold text-white capitalize">{fusion.emotion}</span>
            <div className="w-full bg-slate-800 h-1.5 rounded-full mt-2">
              <div className="bg-primary h-full rounded-full" style={{width: `${fusion.emotion_confidence*100}%`}}></div>
            </div>
          </div>
          
          <div className="p-3 bg-slate-950/50 rounded-xl border border-white/5">
            <span className="text-[10px] text-slate-500 uppercase block mb-1">Alert Decision</span>
            <span className="text-lg font-bold text-white">
              {fusion.fused_confidence > 0.6 ? "TRIGGER" : "MONITORING"}
            </span>
          </div>
        </div>

        {/* Flags & Notes */}
        {(fusion.flags.length > 0 || fusion.notes.length > 0) && (
          <div className="space-y-2">
            {fusion.flags.map((f, i) => (
              <div key={i} className="flex items-center gap-2 text-xs text-error font-medium bg-error/10 p-2 rounded-lg border border-error/20">
                <span className="relative flex h-2 w-2">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-error opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-2 w-2 bg-error"></span>
                </span>
                {f}
              </div>
            ))}
            {fusion.notes.map((n, i) => (
                <div key={i} className="text-[11px] text-slate-400 italic flex items-start gap-2">
                    <div className="w-1 h-1 rounded-full bg-slate-600 mt-1.5 shrink-0"></div>
                    {n}
                </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
});

export default EmotionPanel;
