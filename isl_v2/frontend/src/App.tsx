import { useCallback, useState } from "react";
import Navbar from "./components/Navbar";
import LiveFeed from "./components/LiveFeed";
import GestureCard from "./components/GestureCard";
import SentencePanel from "./components/SentencePanel";
import Analytics from "./components/Analytics";
import AlertHistory from "./components/AlertHistory";
import LanguageSwitcher from "./components/LanguageSwitcher";
import RAGAdvice from "./components/RAGAdvice";
import EmotionPanel from "./components/EmotionPanel";
import { useSocket } from "./hooks/useSocket";

export default function App() {
  const [language, setLanguage] = useState<string>("en");

  const { alert, history, sendFrameData } = useSocket("ws://localhost:8000/ws", language);

  const handleFrameData = useCallback(
    (hands: number[], emotion: number[] | null) => {
        sendFrameData(hands, emotion);
    }, 
    [sendFrameData]
  );

  const currentSentence = alert && alert[`sentence_${language}` as keyof typeof alert] as string | undefined;

  const handleLanguageChange = useCallback((lang: string) => {
    setLanguage(lang);
  }, []);

  return (
    <div className="min-h-screen bg-slate-950 font-sans text-slate-200 selection:bg-primary selection:text-white flex flex-col">
      <Navbar>
        <LanguageSwitcher language={language} onChange={handleLanguageChange} />
      </Navbar>

      <main className="flex-1 container mx-auto p-4 lg:p-6 max-w-7xl">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">

          {/* ── Left column: Camera + Alert History ── */}
          <div className="lg:col-span-5 flex flex-col gap-5">
            <LiveFeed onFrameData={handleFrameData} />
            <EmotionPanel fusion={alert?.fusion} />
            <AlertHistory history={history} />
          </div>

          {/* ── Right column: Prediction + Sentence + RAG + Stats ── */}
          <div className="lg:col-span-7 flex flex-col gap-5">
            <GestureCard alert={alert} />
            <SentencePanel sentence={currentSentence} />
            <RAGAdvice advice={alert?.rag_advice} />
            <Analytics history={history} />
          </div>

        </div>
      </main>
    </div>
  );
}
