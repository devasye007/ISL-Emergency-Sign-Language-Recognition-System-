import { memo } from "react";
import { GestureAlert } from "../types";

const Analytics = memo(function Analytics({ history }: { history: GestureAlert[] }) {
    const highCount = history?.filter(h => h.severity === 'high')?.length || 0;
    const total = history?.length || 0;

    return (
        <div className="flex flex-col md:flex-row gap-4 w-full">
            <div className="stat bg-base-200 rounded-box border border-white/5 hover:border-white/10 transition-all duration-300">
                <div className="stat-figure text-secondary">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" className="inline-block w-8 h-8 stroke-current">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                </div>
                <div className="stat-title">Total Detections</div>
                <div className="stat-value transition-all duration-300">{total}</div>
                <div className="stat-desc">For this active session</div>
            </div>

            <div className="stat bg-base-200 rounded-box border border-white/5 hover:border-white/10 transition-all duration-300">
                <div className="stat-figure text-error">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" className="inline-block w-8 h-8 stroke-current">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                    </svg>
                </div>
                <div className="stat-title">High Severity Alerts</div>
                <div className="stat-value text-error transition-all duration-300">{highCount}</div>
                <div className="stat-desc">Actions requiring immediate attention</div>
            </div>
        </div>
    );
});

export default Analytics;
