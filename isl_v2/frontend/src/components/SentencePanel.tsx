import { memo } from "react";

const SentencePanel = memo(function SentencePanel({ sentence }: { sentence?: string }) {
    return (
        <div className="card bg-primary text-primary-content shadow-xl relative overflow-hidden min-h-[100px]">
            <div className="absolute top-0 right-0 p-8 opacity-10">
                <svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
                </svg>
            </div>
            <div className="card-body relative z-10">
                <h2 className="text-sm font-bold uppercase tracking-widest text-primary-content/70">AI Generated Translation</h2>
                <p className="text-2xl font-medium leading-relaxed mt-1 transition-all duration-500 ease-in-out min-h-[2rem]">
                    {sentence || "Awaiting gesture detection..."}
                </p>
            </div>
        </div>
    );
});

export default SentencePanel;
