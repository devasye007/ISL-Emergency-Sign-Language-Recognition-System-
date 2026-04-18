import { memo } from "react";

const LANGS = [
  { code: "en", label: "English", flag: "🇬🇧" },
  { code: "hi", label: "हिंदी",   flag: "🇮🇳" },
  { code: "ta", label: "தமிழ்",  flag: "🇮🇳" },
];

interface Props {
  language: string;
  onChange: (lang: string) => void;
}

const LanguageSwitcher = memo(function LanguageSwitcher({ language, onChange }: Props) {
  return (
    <div className="flex gap-2 items-center">
      {LANGS.map(({ code, label, flag }) => (
        <button
          key={code}
          id={`lang-btn-${code}`}
          onClick={() => onChange(code)}
          className={`btn btn-sm gap-1 transition-all duration-200 ${
            language === code
              ? "btn-primary"
              : "btn-ghost border border-white/10 hover:border-white/30"
          }`}
        >
          <span>{flag}</span>
          <span className="hidden sm:inline">{label}</span>
          <span className="sm:hidden text-xs uppercase">{code}</span>
        </button>
      ))}
    </div>
  );
});

export default LanguageSwitcher;
