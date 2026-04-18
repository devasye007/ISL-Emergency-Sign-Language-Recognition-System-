import { useEffect, useRef } from "react";
import { Camera } from "@mediapipe/camera_utils";
import { drawConnectors, drawLandmarks } from "@mediapipe/drawing_utils";
import { HAND_CONNECTIONS, Hands } from "@mediapipe/hands";
import { FaceMesh, FACEMESH_TESSELATION } from "@mediapipe/face_mesh";

const SEND_INTERVAL_MS = 60;

// Face landmark indices for emotion extraction
const LEFT_EYE_TOP = 386, LEFT_EYE_BOTTOM = 374;
const RIGHT_EYE_TOP = 159, RIGHT_EYE_BOTTOM = 145;
const LEFT_BROW_TOP = 293, RIGHT_BROW_TOP = 63;
const MOUTH_LEFT = 61, MOUTH_RIGHT = 291;
const MOUTH_TOP = 13, MOUTH_BOTTOM = 14;
const NOSE_TIP = 1, CHIN = 152;
const LEFT_CHEEK = 234, RIGHT_CHEEK = 454;

const KEY_INDICES = [
  LEFT_EYE_TOP, LEFT_EYE_BOTTOM, RIGHT_EYE_TOP, RIGHT_EYE_BOTTOM,
  LEFT_BROW_TOP, RIGHT_BROW_TOP, MOUTH_LEFT, MOUTH_RIGHT,
  MOUTH_TOP, MOUTH_BOTTOM, NOSE_TIP, CHIN, LEFT_CHEEK, RIGHT_CHEEK
];

interface Props {
  onFrameData: (hands: number[], emotion: number[] | null) => void;
}

export default function LiveFeed({ onFrameData }: Props) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    let mounted = true;
    let camera: Camera;
    let lastSentAt = 0;
    
    // Shared results containers
    let currentHandData: number[] = [];
    let currentEmotionFeatures: number[] | null = null;

    const hands = new Hands({
      locateFile: (f) => `https://cdn.jsdelivr.net/npm/@mediapipe/hands/${f}`,
    });
    hands.setOptions({
      maxNumHands: 2,
      modelComplexity: 0,
      minDetectionConfidence: 0.6,
      minTrackingConfidence: 0.5,
    });

    const faceMesh = new FaceMesh({
      locateFile: (f) => `https://cdn.jsdelivr.net/npm/@mediapipe/face_mesh/${f}`,
    });
    faceMesh.setOptions({
      maxNumFaces: 1,
      refineLandmarks: true,
      minDetectionConfidence: 0.5,
      minTrackingConfidence: 0.5,
    });

    const dist = (p1: any, p2: any) => 
      Math.sqrt(Math.pow(p1.x - p2.x, 2) + Math.pow(p1.y - p2.y, 2) + Math.pow(p1.z - p2.z, 2));

    faceMesh.onResults((results) => {
      if (!mounted || !results.multiFaceLandmarks?.length) {
          currentEmotionFeatures = null;
          return;
      }
      
      const face_lms = results.multiFaceLandmarks[0];
      const faceHeight = dist(face_lms[NOSE_TIP], face_lms[CHIN]);
      if (faceHeight < 1e-6) return;

      // Extract 8 primary ratios
      const eyeL = dist(face_lms[LEFT_EYE_TOP], face_lms[LEFT_EYE_BOTTOM]) / faceHeight;
      const eyeR = dist(face_lms[RIGHT_EYE_TOP], face_lms[RIGHT_EYE_BOTTOM]) / faceHeight;
      const browL = (face_lms[LEFT_EYE_TOP].y - face_lms[LEFT_BROW_TOP].y) / faceHeight;
      const browR = (face_lms[RIGHT_EYE_TOP].y - face_lms[RIGHT_BROW_TOP].y) / faceHeight;
      const mouthO = dist(face_lms[MOUTH_TOP], face_lms[MOUTH_BOTTOM]) / faceHeight;
      const mouthW = dist(face_lms[MOUTH_LEFT], face_lms[MOUTH_RIGHT]) / faceHeight;
      const eyeAsym = Math.abs(eyeL - eyeR);
      const browAsym = Math.abs(browL - browR);

      const primary = [eyeL, eyeR, browL, browR, mouthO, mouthW, eyeAsym, browAsym];

      // Extract 91 pairwise distances
      const secondary: number[] = [];
      for (let i = 0; i < KEY_INDICES.length; i++) {
        for (let j = i + 1; j < KEY_INDICES.length; j++) {
            secondary.push(dist(face_lms[KEY_INDICES[i]], face_lms[KEY_INDICES[j]]) / faceHeight);
        }
      }
      currentEmotionFeatures = [...primary, ...secondary];
    });

    hands.onResults((results) => {
      if (!mounted || !canvasRef.current || !videoRef.current) return;
      const cvs = canvasRef.current;
      const ctx = cvs.getContext("2d");
      if (!ctx) return;

      const vw = videoRef.current.videoWidth || 640;
      const vh = videoRef.current.videoHeight || 480;
      if (cvs.width !== vw) cvs.width = vw;
      if (cvs.height !== vh) cvs.height = vh;

      ctx.save();
      ctx.clearRect(0, 0, vw, vh);
      ctx.drawImage(results.image, 0, 0, vw, vh);

      if (results.multiHandLandmarks) {
        for (const lms of results.multiHandLandmarks) {
          drawConnectors(ctx, lms, HAND_CONNECTIONS, { color: "#60A5FA", lineWidth: 2 });
          drawLandmarks(ctx, lms, { color: "#ffffff", lineWidth: 1, radius: 2 });
        }
      }
      ctx.restore();

      // Collect hand data
      if (results.multiHandLandmarks?.length) {
        const values = new Array(results.multiHandLandmarks.length * 21 * 3);
        let idx = 0;
        for (const hand of results.multiHandLandmarks) {
          for (const lm of hand) {
            values[idx++] = lm.x; values[idx++] = lm.y; values[idx++] = lm.z;
          }
        }
        currentHandData = values;
      } else {
        currentHandData = [];
      }

      // Throttled transmit
      const now = Date.now();
      if (now - lastSentAt >= SEND_INTERVAL_MS) {
        onFrameData(currentHandData, currentEmotionFeatures);
        lastSentAt = now;
      }
    });

    if (videoRef.current) {
      camera = new Camera(videoRef.current, {
        onFrame: async () => {
          if (!videoRef.current) return;
          await hands.send({ image: videoRef.current });
          await faceMesh.send({ image: videoRef.current });
        },
        width: 640,
        height: 480,
      });
      camera.start();
    }

    return () => {
      mounted = false;
      camera?.stop();
      hands.close();
      faceMesh.close();
    };
  }, [onFrameData]);

  return (
    <div className="card bg-base-200 shadow-xl border border-white/5 overflow-hidden">
      <div className="card-body p-4 relative">
        <h2 className="card-title text-sm uppercase tracking-widest text-slate-400 mb-2">Multi-Modal Signal Input</h2>
        <div className="relative aspect-video rounded-xl overflow-hidden bg-black flex items-center justify-center">
          <video ref={videoRef} className="hidden" playsInline muted />
          <canvas ref={canvasRef} className="absolute inset-0 w-full h-full object-cover" />
        </div>
      </div>
    </div>
  );
}
