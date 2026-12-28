import React, { useRef, useState } from "react";
import { Mic, Square, Upload, Volume2, Loader2 } from "lucide-react";
import { tutorApi } from "../services/api";
import type { AudioTutorResponse } from "../types/banking";

export const VoiceTutorView: React.FC = () => {
  const [recording, setRecording] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<AudioTutorResponse | null>(null);
  const recorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);

  const submitAudio = async (blob: Blob, name: string) => {
    setLoading(true);
    setError(null);
    try {
      const data = await tutorApi.askAudio(blob, name);
      setResult(data);
    } catch (err: any) {
      setError(err.message || "Audio analysis failed.");
    } finally {
      setLoading(false);
    }
  };

  const toggleRecording = async () => {
    if (recording && recorderRef.current) {
      recorderRef.current.stop();
      setRecording(false);
      return;
    }
    setError(null);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const rec = new MediaRecorder(stream);
      chunksRef.current = [];
      rec.ondataavailable = (e) => {
        if (e.data.size > 0) chunksRef.current.push(e.data);
      };
      rec.onstop = () => {
        stream.getTracks().forEach((t) => t.stop());
        const blob = new Blob(chunksRef.current, { type: "audio/webm" });
        submitAudio(blob, "spoken_question.webm");
      };
      recorderRef.current = rec;
      rec.start();
      setRecording(true);
    } catch {
      setError("Microphone access unavailable. You can upload an MP3/WAV/WEBM file below.");
    }
  };

  const handleUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    if (!file.type.startsWith("audio/")) {
      setError("Please select a valid audio file (MP3, WAV, WEBM, OGG, M4A).");
      return;
    }
    submitAudio(file, file.name);
  };

  const speakAnswer = (text: string) => {
    if ("speechSynthesis" in window) {
      window.speechSynthesis.cancel();
      window.speechSynthesis.speak(new SpeechSynthesisUtterance(text));
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
      <div className="card">
        <h2 style={{ margin: 0 }}>Voice Banking Tutor</h2>
        <p style={{ margin: "4px 0 16px", color: "#475569", fontSize: "0.9rem" }}>
          Speak your banking question or upload an audio clip to get a transcript, detected intent,
          understanding score, and simple answer.
        </p>

        <div style={{ display: "flex", flexWrap: "wrap", gap: 12, alignItems: "center" }}>
          <button
            type="button"
            className={`btn ${recording ? "btn-danger" : "btn-primary"}`}
            onClick={toggleRecording}
            disabled={loading}
          >
            {recording ? <Square size={16} /> : <Mic size={16} />}
            {recording ? "Stop Recording & Analyze" : "Start Microphone Recording"}
          </button>

          <label className="btn btn-secondary" style={{ cursor: "pointer" }}>
            <Upload size={16} /> Upload Audio File
            <input
              type="file"
              accept="audio/*"
              style={{ display: "none" }}
              onChange={handleUpload}
              disabled={loading}
            />
          </label>

          {loading && (
            <span style={{ display: "inline-flex", alignItems: "center", gap: 6, color: "#0f4c81" }}>
              <Loader2 size={16} /> Processing audio...
            </span>
          )}
        </div>

        {error && <div className="alert-error">{error}</div>}
      </div>

      {result ? (
        <div className="card">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 10 }}>
            <h3 style={{ margin: 0 }}>Voice Analysis Result</h3>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => speakAnswer(result.answer)}
            >
              <Volume2 size={16} /> Read Answer Aloud
            </button>
          </div>

          <div className="grid-2" style={{ marginTop: 14 }}>
            <div style={{ padding: 14, background: "#f8fafc", borderRadius: 10, border: "1px solid #e2e8f0" }}>
              <div style={{ fontSize: "0.78rem", color: "#475569", fontWeight: 600 }}>TRANSCRIPT</div>
              <p style={{ margin: "6px 0 0" }}>&ldquo;{result.transcript}&rdquo;</p>
            </div>
            <div style={{ padding: 14, background: "#f8fafc", borderRadius: 10, border: "1px solid #e2e8f0" }}>
              <div style={{ fontSize: "0.78rem", color: "#475569", fontWeight: 600 }}>INTENT &amp; CLARITY SCORE</div>
              <p style={{ margin: "6px 0 0" }}>
                <strong>Intent:</strong> {result.intent}
              </p>
              <p style={{ margin: "4px 0 0" }}>
                <strong>Understanding Score:</strong> {result.understanding_score} / 100
              </p>
            </div>
          </div>

          <div style={{ marginTop: 16 }}>
            <strong>Tutor Answer:</strong>
            <p style={{ margin: "6px 0 0", whiteSpace: "pre-wrap" }}>{result.answer}</p>
          </div>
        </div>
      ) : (
        <div className="card empty-state">
          <Mic size={32} />
          <p style={{ margin: "8px 0 0" }}>
            Record a spoken banking question or upload an audio file to see the analysis here.
          </p>
        </div>
      )}
    </div>
  );
};
