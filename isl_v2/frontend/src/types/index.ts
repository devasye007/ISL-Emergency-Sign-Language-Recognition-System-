export interface GestureAlert {
    gesture: string;
    confidence: number;
    sentence_en: string;
    sentence_hi: string;
    sentence_ta: string;
    severity: "high" | "medium" | "low";
    timestamp: string;
    rag_advice?: string;
    fusion?: {
        emotion: string;
        emotion_confidence: number;
        fused_confidence: number;
        severity: string;
        flags: string[];
        notes: string[];
    };
}
