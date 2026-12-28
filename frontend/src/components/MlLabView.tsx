import React, { useEffect, useState } from "react";
import { Cpu, Video, Loader2 } from "lucide-react";
import { mlLabApi, tutorApi } from "../services/api";
import type { VideoTutorResponse } from "../types/banking";

export const MlLabView: React.FC = () => {
  const [query, setQuery] = useState("Do I need to enter my UPI PIN to receive money?");
  const [clsResult, setClsResult] = useState<any>(null);
  const [product, setProduct] = useState("upi_safety");
  const [temp, setTemp] = useState(0.8);
  const [scenario, setScenario] = useState<string | null>(null);
  const [termsInput, setTermsInput] = useState(
    "The Deposit Insurance and Credit Guarantee Corporation insures principal and interest up to Rs 5,00,000 per depositor per insured bank."
  );
  const [summary, setSummary] = useState<string | null>(null);
  const [m2Metrics, setM2Metrics] = useState<any>(null);
  const [m4Status, setM4Status] = useState<any>(null);
  const [m4Question, setM4Question] = useState("What is a BSBDA account?");
  const [m4Answer, setM4Answer] = useState<string | null>(null);
  const [videoRes, setVideoRes] = useState<VideoTutorResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    mlLabApi.getM2Metrics().then(setM2Metrics).catch(() => {});
    mlLabApi.getM4Status().then(setM4Status).catch(() => {});
  }, []);

  const runClassify = async () => {
    setLoading(true);
    setError(null);
    try {
      setClsResult(await mlLabApi.classifyProduct(query));
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  const runScenario = async () => {
    setLoading(true);
    setError(null);
    try {
      const r = await mlLabApi.generateScenario(product, temp, 20, 0.9);
      setScenario(r.scenario);
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  const runSummarize = async () => {
    setLoading(true);
    setError(null);
    try {
      const r = await mlLabApi.summarizeTerms(termsInput);
      setSummary(r.summary);
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  const runM4 = async () => {
    setLoading(true);
    setError(null);
    try {
      const r = await mlLabApi.askM4Offline(m4Question);
      setM4Answer(r.answer);
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  const handleVideoUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setLoading(true);
    setError(null);
    try {
      setVideoRes(await tutorApi.analyzeVideo(file));
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
      {error && <div className="alert-error">{error}</div>}

      <div className="grid-2">
        <div className="card">
          <h3 style={{ margin: "0 0 8px", display: "flex", alignItems: "center", gap: 8 }}>
            <Cpu size={18} /> Module 2: Encoder Product Classifier
          </h3>
          <div className="form-group">
            <input type="text" value={query} onChange={(e) => setQuery(e.target.value)} />
          </div>
          <button type="button" className="btn btn-primary" onClick={runClassify} disabled={loading}>
            Classify Product
          </button>
          {clsResult && (
            <div style={{ marginTop: 12, fontSize: "0.88rem" }}>
              <strong>Predicted:</strong> {clsResult.predicted_product} ({(clsResult.confidence * 100).toFixed(1)}%)
            </div>
          )}
        </div>

        <div className="card">
          <h3 style={{ margin: "0 0 8px" }}>Module 2: Decoder Scenario Generator</h3>
          <div className="form-group">
            <label htmlFor="m2-prod">Product &amp; Temperature ({temp})</label>
            <div style={{ display: "flex", gap: 8 }}>
              <select id="m2-prod" value={product} onChange={(e) => setProduct(e.target.value)}>
                <option value="upi_safety">upi_safety</option>
                <option value="loans_emi">loans_emi</option>
                <option value="savings_account">savings_account</option>
                <option value="cheques_statements">cheques_statements</option>
                <option value="deposit_insurance">deposit_insurance</option>
              </select>
              <input
                type="range"
                min="0.2"
                max="1.5"
                step="0.1"
                value={temp}
                onChange={(e) => setTemp(parseFloat(e.target.value))}
              />
            </div>
          </div>
          <button type="button" className="btn btn-primary" onClick={runScenario} disabled={loading}>
            Generate Scenario
          </button>
          {scenario && <p style={{ marginTop: 10, fontSize: "0.88rem" }}>{scenario}</p>}
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <h3 style={{ margin: "0 0 8px" }}>Module 2: Encoder-Decoder Terms Summarizer</h3>
          <div className="form-group">
            <textarea rows={3} value={termsInput} onChange={(e) => setTermsInput(e.target.value)} />
          </div>
          <button type="button" className="btn btn-primary" onClick={runSummarize} disabled={loading}>
            Summarize Terms
          </button>
          {summary && <p style={{ marginTop: 10, fontSize: "0.88rem" }}><strong>Summary:</strong> {summary}</p>}
        </div>

        <div className="card">
          <h3 style={{ margin: "0 0 8px", display: "flex", alignItems: "center", gap: 8 }}>
            <Video size={18} /> Module 1: Banking Video Quizzer
          </h3>
          <p style={{ fontSize: "0.84rem", color: "#475569" }}>
            Upload a short MP4/WEBM banking-basics video to generate a summary, MCQs, and key terms.
          </p>
          <input type="file" accept="video/mp4,video/webm,video/quicktime" onChange={handleVideoUpload} disabled={loading} />
          {loading && <div style={{ marginTop: 8 }}><Loader2 size={16} /> Processing...</div>}
          {videoRes && (
            <div style={{ marginTop: 12, fontSize: "0.86rem" }}>
              <p><strong>Summary:</strong> {videoRes.summary}</p>
              <strong>MCQs:</strong>
              <ul>
                {videoRes.mcqs.map((m, i) => (
                  <li key={i}>{m.question} (Ans: {m.correct_answer})</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <h3 style={{ margin: "0 0 8px" }}>Module 2 Training Metrics</h3>
          {m2Metrics ? (
            <div style={{ fontSize: "0.86rem" }}>
              <div><strong>Encoder Test Accuracy:</strong> {(m2Metrics.encoder_only?.test_accuracy * 100).toFixed(1)}%</div>
              <div><strong>Decoder Val Perplexity Proxy:</strong> {m2Metrics.decoder_only?.perplexity_proxy}</div>
              <div><strong>Seq2Seq Token F1:</strong> {m2Metrics.encoder_decoder?.test_token_overlap_f1}</div>
            </div>
          ) : (
            <div style={{ fontSize: "0.85rem", color: "#475569" }}>Metrics will appear once Module 2 is running.</div>
          )}
        </div>

        <div className="card">
          <h3 style={{ margin: "0 0 8px" }}>Module 4: Offline Ollama Camp Tutor</h3>
          <div style={{ fontSize: "0.84rem", color: "#475569", marginBottom: 8 }}>
            Status:{" "}
            {m4Status?.adapter_ready
              ? `Ready (${m4Status.active_model || "Ollama"})`
              : "Offline model not detected (start Ollama with qwen2.5:1.5b)"}
            {m4Status?.eval_comparison && (
              <div style={{ marginTop: 4 }}>
                <strong>20-Case Eval:</strong> Base F1{" "}
                {m4Status.eval_comparison.base_avg_f1} &rarr; Tuned F1{" "}
                {m4Status.eval_comparison.tuned_avg_f1}
              </div>
            )}
          </div>
          <div style={{ display: "flex", gap: 8 }}>
            <input
              type="text"
              style={{ flex: 1, padding: 8, borderRadius: 8, border: "1px solid #e2e8f0" }}
              value={m4Question}
              onChange={(e) => setM4Question(e.target.value)}
            />
            <button type="button" className="btn btn-secondary" onClick={runM4} disabled={loading}>
              Ask Offline
            </button>
          </div>
          {m4Answer && <p style={{ marginTop: 10, fontSize: "0.88rem" }}>{m4Answer}</p>}
        </div>
      </div>
    </div>
  );
};
