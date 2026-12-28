import React, { useEffect, useState } from "react";
import { WifiOff, Send, Loader2, CheckCircle2 } from "lucide-react";
import { mlLabApi } from "../services/api";

const OFFLINE_PROMPTS = [
  "What is a CIBIL score and what is a good CIBIL score in India?",
  "How do I set up and use UPI step by step?",
  "What is the difference between UPI, IMPS, NEFT, and RTGS?",
  "How much of my fixed deposit is protected by DICGC?",
];

export const OfflineTutorView: React.FC = () => {
  const [status, setStatus] = useState<any>(null);
  const [question, setQuestion] = useState(OFFLINE_PROMPTS[0]);
  const [answer, setAnswer] = useState<string | null>(null);
  const [sourceModel, setSourceModel] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    mlLabApi.getM4Status().then(setStatus).catch(() => {});
  }, []);

  const askOffline = async (qText: string) => {
    if (!qText.trim()) return;
    setQuestion(qText);
    setLoading(true);
    setError(null);
    try {
      const res = await mlLabApi.askM4Offline(qText);
      setAnswer(res.answer);
      setSourceModel(res.source);
    } catch (err: any) {
      setError(err.message || "Offline tutor is currently unavailable.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
      <div className="page-hero">
        <h2>Offline Camp Tutor</h2>
        <p>
          Runs 100% locally without internet for rural and digital-literacy camps using your
          on-device banking-tuned language model.
        </p>
      </div>

      <div className="stat-grid">
        <div className="stat-tile">
          <div className="stat-label">Local Engine Status</div>
          <div className="stat-value" style={{ fontSize: "1.05rem", display: "flex", alignItems: "center", gap: 6 }}>
            <CheckCircle2 size={18} color={status?.adapter_ready ? "#16a34a" : "#dc2626"} />
            {status?.adapter_ready ? status.active_model || "Ready" : "Waiting for Ollama"}
          </div>
        </div>
        {status?.eval_comparison && (
          <>
            <div className="stat-tile">
              <div className="stat-label">Base Model Accuracy (F1)</div>
              <div className="stat-value">{status.eval_comparison.base_avg_f1}</div>
            </div>
            <div className="stat-tile">
              <div className="stat-label">Banking-Tuned Accuracy (F1)</div>
              <div className="stat-value" style={{ color: "#0d9488" }}>
                {status.eval_comparison.tuned_avg_f1}
              </div>
            </div>
          </>
        )}
      </div>

      <div className="card">
        <h3 style={{ margin: "0 0 10px", display: "flex", alignItems: "center", gap: 8 }}>
          <WifiOff size={18} color="#0d9488" /> Ask the Offline Banking Tutor
        </h3>

        <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginBottom: 14 }}>
          {OFFLINE_PROMPTS.map((p) => (
            <button
              key={p}
              type="button"
              className="btn btn-secondary"
              style={{ fontSize: "0.8rem", padding: "6px 12px" }}
              onClick={() => askOffline(p)}
              disabled={loading}
            >
              {p}
            </button>
          ))}
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            askOffline(question);
          }}
          style={{ display: "flex", gap: 8 }}
        >
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask any banking question offline..."
            style={{ flex: 1, padding: "10px 14px", borderRadius: 10, border: "1px solid #e2e8f0" }}
          />
          <button type="submit" className="btn btn-primary" disabled={loading || !question.trim()}>
            {loading ? <Loader2 size={16} /> : <Send size={16} />}
            {loading ? "Thinking..." : "Ask Offline"}
          </button>
        </form>

        {error && <div className="alert-error">{error}</div>}

        {answer && (
          <div style={{ marginTop: 16, padding: 16, background: "#f8fafc", borderRadius: 12, border: "1px solid #e2e8f0" }}>
            <div style={{ fontSize: "0.76rem", color: "#475569", marginBottom: 6 }}>
              Answered locally by <strong>{sourceModel}</strong>
            </div>
            <div style={{ whiteSpace: "pre-wrap", fontSize: "0.95rem" }}>{answer}</div>
          </div>
        )}
      </div>
    </div>
  );
};
