import { useEffect, useRef } from "react";
import { Camera } from "@mediapipe/camera_utils";
import { drawConnectors, drawLandmarks } from "@mediapipe/drawing_utils";
import { HAND_CONNECTIONS, Hands } from "@mediapipe/hands";

const LANDMARK_SEND_INTERVAL_MS = 100;

function flattenHands(results) {
  const values = [];
  if (results.multiHandLandmarks) {
    results.multiHandLandmarks.forEach((hand) => {
      hand.forEach((landmark) => {
        values.push(landmark.x, landmark.y, landmark.z);
      });
    });
  }

  if (values.length === 63) {
    values.push(...new Array(63).fill(0));
  }
  if (values.length > 126) {
    return values.slice(0, 126);
  }
  if (values.length < 126) {
    values.push(...new Array(126 - values.length).fill(0));
  }

  return values;
}

export default function CameraFeed({ onLandmarks }) {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);

  useEffect(() => {
    if (!videoRef.current || !canvasRef.current) {
      return undefined;
    }

    let mounted = true;
    let camera;
    let lastSentAt = 0;

    const hands = new Hands({
      locateFile: (file) => `https://cdn.jsdelivr.net/npm/@mediapipe/hands/${file}`,
    });

    hands.setOptions({
      maxNumHands: 2,
      modelComplexity: 1,
      minDetectionConfidence: 0.7,
      minTrackingConfidence: 0.7,
    });

    hands.onResults((results) => {
      if (!mounted || !canvasRef.current || !videoRef.current) {
        return;
      }

      const canvas = canvasRef.current;
      const ctx = canvas.getContext("2d");
      canvas.width = videoRef.current.videoWidth || 960;
      canvas.height = videoRef.current.videoHeight || 720;

      ctx.save();
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.drawImage(results.image, 0, 0, canvas.width, canvas.height);

      if (results.multiHandLandmarks) {
        for (const landmarks of results.multiHandLandmarks) {
          drawConnectors(ctx, landmarks, HAND_CONNECTIONS, { color: "#DC2626", lineWidth: 3 });
          drawLandmarks(ctx, landmarks, { color: "#F8FAFC", fillColor: "#0F172A", radius: 3 });
        }
      }
      ctx.restore();

      const now = Date.now();
      if (now - lastSentAt >= LANDMARK_SEND_INTERVAL_MS) {
        onLandmarks(flattenHands(results));
        lastSentAt = now;
      }
    });

    const boot = async () => {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: 960, height: 720, facingMode: "user" },
        audio: false,
      });

      if (!videoRef.current) {
        return;
      }

      videoRef.current.srcObject = stream;
      await videoRef.current.play();

      camera = new Camera(videoRef.current, {
        onFrame: async () => {
          await hands.send({ image: videoRef.current });
        },
        width: 960,
        height: 720,
      });

      camera.start();
    };

    boot().catch((error) => {
      console.error("Camera initialization failed", error);
    });

    return () => {
      mounted = false;
      hands.close();

      if (camera?.video?.srcObject) {
        camera.video.srcObject.getTracks().forEach((track) => track.stop());
      }
    };
  }, [onLandmarks]);

  return (
    <div className="relative overflow-hidden rounded-3xl border border-white/10 bg-slate-900/70 p-3 shadow-panel">
      <div className="mb-3 flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold text-white">Camera Feed</h2>
          <p className="text-sm text-slate-400">Client-side MediaPipe Hands with live skeleton overlay</p>
        </div>
        <span className="rounded-full border border-emergency/30 bg-emergency/10 px-3 py-1 text-xs font-medium uppercase tracking-[0.2em] text-emergency">
          Live
        </span>
      </div>

      <div className="relative aspect-video overflow-hidden rounded-2xl bg-black">
        <video ref={videoRef} className="hidden" playsInline muted />
        <canvas ref={canvasRef} className="h-full w-full object-cover" />
      </div>
    </div>
  );
}
