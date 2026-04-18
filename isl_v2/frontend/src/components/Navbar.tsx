import { memo } from "react";

const Navbar = memo(function Navbar({
  children,
}: {
  children?: React.ReactNode;
}) {
  return (
    <div className="navbar bg-base-300 shadow-xl border-b border-white/5 relative z-10 rounded-b-2xl px-6 gap-4">
      <div className="flex-1">
        <span className="text-2xl font-bold tracking-tight bg-gradient-to-r from-primary to-secondary bg-clip-text text-transparent">
          AI ISL Dashboard
        </span>
      </div>
      <div className="flex-none flex items-center gap-4">
        {children}
        <div className="badge badge-accent badge-outline animate-pulse whitespace-nowrap">
          Live Tracking
        </div>
      </div>
    </div>
  );
});

export default Navbar;
