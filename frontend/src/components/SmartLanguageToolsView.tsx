import React, { useEffect, useState } from "react";
import { Sparkles, Tag, FileText, BarChart3, Loader2 } from "lucide-react";
import { mlLabApi } from "../services/api";

export const SmartLanguageToolsView: React.FC = () => {
  const [query, setQuery] = useState("What is a CIBIL score and how do I improve it?");
  const [clsResult, setClsResult] = useState<any>(null);
  const [product, setProduct] = useState("upi_safety");
  const [temp, setTemp] = useState(0.8);
  const [scenario, setScenario] = useState<string | null>(null);
  const [termsInput, setTermsInput] = useState(
    "A CIBIL score is a 3-digit credit score from 300 to 900. Paying EMIs on time and keeping credit utilization under 30 percent helps maintain a score above 750."
  );
  const [summary, setSummary] = useState<string | null>(null);
  const [metrics, setMetrics] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    mlLabApi.getM2Metrics().then(setMetrics).catch(() => {});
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

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
      <div className="page-hero">
        <h2>Smart Language Tools</h2>
        <p>
          Classify banking questions by product, generate real-life money scenarios, and summarize
          complex banking terms into plain English.
        </p>
      </div>

      {error && <div className="alert-error">{error}</div>}

      {metrics && (
        <div className="stat-grid">
          <div className="stat-tile">
            <div className="stat-label">Product Classifier Accuracy</div>
            <div className="stat-value">
              {((metrics.encoder_only?.test_accuracy || 0) * 100).toFixed(1)}%
            </div>
          </div>
          <div className="stat-tile">
            <div className="stat-label">Scenario Generator Perplexity</div>
            <div className="stat-value">{metrics.decoder_only?.perplexity_proxy}</div>
          </div>
          <div className="stat-tile">
            <div className="stat-label">Terms Summarizer F1</div>
            <div className="stat-value">
              {((metrics.encoder_decoder?.test_token_overlap_f1 || 0) * 100).toFixed(1)}%
            </div>
          </div>
        </div>
      )}

      <div className="grid-2">
        <div className="card">
          <h3 style={{ margin: "0 0 10px", display: "flex", alignItems: "center", gap: 8 }}>
            <Tag size={18} color="#1d4ed8" /> Banking Product Classifier
          </h3>
          <div className="form-group">
            <label htmlFor="cls-query">Enter a customer banking question</label>
            <input
              id="cls-query"
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />
          </div>
          <button type="button" className="btn btn-primary" onClick={runClassify} disabled={loading}>
            {loading ? <Loader2 size={16} /> : <Tag size={16} />} Classify Topic
          </button>
          {clsResult && (
            <div style={{ marginTop: 14, padding: 12, background: "#f8fafc", borderRadius: 10, border: "1px solid #e2e8f0" }}>
              <div>
                <strong>Detected Category:</strong>{" "}
                <span className="badge-credit">{clsResult.predicted_product}</span>
              </div>
              <div style={{ fontSize: "0.84rem", color: "#475569", marginTop: 4 }}>
                Confidence: {(clsResult.confidence * 100).toFixed(1)}%
              </div>
            </div>
          )}
        </div>

        <div className="card">
          <h3 style={{ margin: "0 0 10px", display: "flex", alignItems: "center", gap: 8 }}>
            <Sparkles size={18} color="#0d9488" /> Real-Life Money Scenario Generator
          </h3>
          <div className="form-group">
            <label htmlFor="m2-prod">Topic &amp; Creativity (Temperature: {temp})</label>
            <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
              <select id="m2-prod" value={product} onChange={(e) => setProduct(e.target.value)}>
                <option value="upi_safety">UPI &amp; Digital Safety</option>
                <option value="loans_emi">Loans, CIBIL &amp; EMI</option>
                <option value="savings_account">Savings Accounts</option>
                <option value="cheques_statements">Cheques &amp; Statements</option>
                <option value="deposit_insurance">Deposit Insurance (DICGC)</option>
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
          <button type="button" className="btn btn-accent" onClick={runScenario} disabled={loading}>
            Generate Practice Scenario
          </button>
          {scenario && (
            <div style={{ marginTop: 14, padding: 12, background: "#f0fdfa", borderRadius: 10, border: "1px solid #99f6e4", fontSize: "0.9rem" }}>
              {scenario}
            </div>
          )}
        </div>
      </div>

      <div className="card">
        <h3 style={{ margin: "0 0 10px", display: "flex", alignItems: "center", gap: 8 }}>
          <FileText size={18} color="#1d4ed8" /> Product Terms Simplifier
        </h3>
        <div className="form-group">
          <label htmlFor="terms-input">Paste banking or loan terms to summarize</label>
          <textarea
            id="terms-input"
            rows={3}
            value={termsInput}
            onChange={(e) => setTermsInput(e.target.value)}
          />
        </div>
        <button type="button" className="btn btn-primary" onClick={runSummarize} disabled={loading}>
          <BarChart3 size={16} /> Summarize in Plain English
        </button>
        {summary && (
          <div style={{ marginTop: 14, padding: 12, background: "#eff6ff", borderRadius: 10, border: "1px solid #bfdbfe", fontSize: "0.92rem" }}>
            <strong>Plain-English Summary:</strong> {summary}
          </div>
        )}
      </div>
    </div>
  );
};
