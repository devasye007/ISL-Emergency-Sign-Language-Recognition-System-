import { useEffect, useState, useRef, useCallback } from "react";
import { GestureAlert } from "../types";

const THROTTLE_MS = 150;

export function useSocket(url: string, currentLanguage: string) {
    const [alert, setAlert] = useState<GestureAlert | null>(null);
    const [history, setHistory] = useState<GestureAlert[]>([]);
    const ws = useRef<WebSocket | null>(null);
    const lastUpdateAt = useRef<number>(0);
    const pendingAlert = useRef<GestureAlert | null>(null);
    const throttleTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
    const languageRef = useRef(currentLanguage);

    useEffect(() => {
        languageRef.current = currentLanguage;
    }, [currentLanguage]);

    useEffect(() => {
        let reconnectTimer: any;
        const connect = () => {
            const socket = new WebSocket(url);
            ws.current = socket;
            socket.onmessage = (event) => {
                let data: GestureAlert;
                try { 
                    data = JSON.parse(event.data); 
                    console.log("[Browser Checkpoint] WebSocket message received:", data);
                } catch { return; }
                pendingAlert.current = data;
                const now = Date.now();
                const elapsed = now - lastUpdateAt.current;
                if (elapsed >= THROTTLE_MS) {
                    lastUpdateAt.current = now;
                    setAlert(data);
                    setHistory(prev => [data, ...prev].slice(0, 50));
                } else if (!throttleTimer.current) {
                    throttleTimer.current = setTimeout(() => {
                        throttleTimer.current = null;
                        const pending = pendingAlert.current;
                        if (pending) {
                            lastUpdateAt.current = Date.now();
                            setAlert(pending);
                            setHistory(prev => [pending, ...prev].slice(0, 50));
                        }
                    }, THROTTLE_MS - elapsed);
                }
            };
            socket.onclose = () => { reconnectTimer = setTimeout(connect, 1000); };
        };
        connect();
        return () => {
            clearTimeout(reconnectTimer);
            if (throttleTimer.current) clearTimeout(throttleTimer.current);
            ws.current?.close();
        };
    }, [url]);

    const sendFrameData = useCallback((landmarks: number[], emotion_features: number[] | null) => {
        if (ws.current?.readyState === WebSocket.OPEN) {
            ws.current.send(JSON.stringify({ 
                landmarks, 
                emotion_features,
                language: languageRef.current 
            }));
        }
    }, []);

    return { alert, history, sendFrameData };
}
