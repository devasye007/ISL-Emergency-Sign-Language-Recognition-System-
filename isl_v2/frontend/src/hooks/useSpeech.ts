import { useEffect, useRef, useCallback } from "react";

// Maps app language codes to BCP-47 voice codes for Web Speech API
const LANG_CODE: Record<string, string> = {
  en: "en-US",
  hi: "hi-IN",
  ta: "ta-IN",
};

export function useSpeech(language: string) {
  const lastSpokenRef = useRef<string>("");
  const langRef = useRef<string>(language);

  // Keep langRef in sync without causing re-renders
  useEffect(() => {
    langRef.current = language;
  }, [language]);

  const speak = useCallback((sentence: string, gesture: string) => {
    if (!sentence || gesture === lastSpokenRef.current) return;
    if (!window.speechSynthesis) return;

    lastSpokenRef.current = gesture;

    // Cancel any currently playing utterance
    window.speechSynthesis.cancel();

    const utter = new SpeechSynthesisUtterance(sentence);
    utter.lang = LANG_CODE[langRef.current] ?? "en-US";
    utter.rate = 1.0;
    utter.volume = 1.0;

    window.speechSynthesis.speak(utter);
  }, []);

  // Reset "last spoken" when language changes so same gesture speaks again in new lang
  const resetSpoken = useCallback(() => {
    lastSpokenRef.current = "";
    window.speechSynthesis?.cancel();
  }, []);

  return { speak, resetSpoken };
}
