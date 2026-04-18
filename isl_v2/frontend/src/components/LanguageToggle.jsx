const LANGUAGES = [
  { id: "en", label: "EN" },
  { id: "hi", label: "HI" },
  { id: "ta", label: "TA" },
];

export default function LanguageToggle({ language, onChange, translatedMessage }) {
  return (
    <div className="rounded-3xl border border-white/10 bg-white/5 p-6 shadow-panel backdrop-blur">
      <p className="text-sm uppercase tracking-[0.35em] text-emergency/80">Language</p>
      <div className="mt-4 flex gap-3">
        {LANGUAGES.map((item) => (
          <button
            key={item.id}
            type="button"
            onClick={() => onChange(item.id)}
            className={`rounded-2xl px-5 py-3 text-sm font-medium transition ${
              language === item.id
                ? "bg-emergency text-white shadow-lg shadow-emergency/25"
                : "border border-white/10 bg-slate-900/80 text-slate-300 hover:border-emergency/50 hover:text-white"
            }`}
          >
            {item.label}
          </button>
        ))}
      </div>
      <div className="mt-5 rounded-2xl border border-white/10 bg-slate-950/70 p-4">
        <p className="text-xs uppercase tracking-[0.2em] text-slate-500">Translated message</p>
        <p className="mt-2 text-base text-slate-200">{translatedMessage}</p>
      </div>
    </div>
  );
}
