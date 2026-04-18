import { memo } from "react";

interface Props {
  advice?: string;
}

const RAGAdvice = memo(function RAGAdvice({ advice }: Props) {
  if (!advice) return null;

  return (
    <div className="card bg-slate-900 border border-info/20 shadow-xl overflow-hidden animate-in fade-in slide-in-from-bottom-4 duration-500">
      <div className="card-body p-5">
        <div className="flex items-center gap-3 mb-2">
          <div className="p-2 bg-info/10 rounded-lg text-info">
            <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
              <path d="m9 12 2 2 4-4" />
            </svg>
          </div>
          <h3 className="font-bold text-info text-sm uppercase tracking-widest">Emergency Knowledge Base (RAG)</h3>
        </div>
        
        <div className="bg-slate-950/50 p-4 rounded-xl border border-white/5">
          <p className="text-slate-300 text-sm leading-relaxed whitespace-pre-line">
            {advice}
          </p>
        </div>
        
        <div className="flex justify-end mt-2">
          <span className="text-[10px] text-slate-500 italic flex items-center gap-1">
            <div className="w-1.5 h-1.5 rounded-full bg-success"></div>
            Source: Official Emergency Procedures
          </span>
        </div>
      </div>
    </div>
  );
});

export default RAGAdvice;
