import React, { useState } from "react";
import { Upload, FileText, Loader2, ShieldAlert, Sparkles } from "lucide-react";
import { mlLabApi, tutorApi } from "../services/api";
import type { ImageDocumentResponse, SyntheticStatement } from "../types/banking";

export const StatementAnalyzerView: React.FC = () => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [question, setQuestion] = useState(
    "Explain all fields and extract transactions from this banking document."
  );
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ImageDocumentResponse | null>(null);
  const [demoStmt, setDemoStmt] = useState<SyntheticStatement | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setError(null);
    setResult(null);
    const file = e.target.files?.[0];
    if (!file) return;

    if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
      setError("Invalid file format. Please upload a JPEG, PNG, or WEBP image.");
      return;
    }
    if (file.size > 10 * 1024 * 1024) {
      setError("File exceeds 10 MB limit.");
      return;
    }
    setSelectedFile(file);
    setPreviewUrl(URL.createObjectURL(file));
    setDemoStmt(null);
  };

  const handleAnalyze = async () => {
    if (!selectedFile) return;
    setLoading(true);
    setError(null);
    try {
      const data = await tutorApi.analyzeDocumentImage(selectedFile, question);
      setResult(data);
    } catch (err: any) {
      setError(err.message || "Failed to analyze document image.");
    } finally {
      setLoading(false);
    }
  };

  const handleLoadSyntheticDemo = async () => {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const res = await mlLabApi.getDemoStatements();
      setDemoStmt(res.statements[0] || null);
    } catch (err: any) {
      setError(err.message || "Failed to load synthetic demo statement.");
    } finally {
      setLoading(false);
    }
  };

  const activeTransactions = result?.transactions || demoStmt?.transactions || [];

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
      <div className="card">
        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", gap: 12, alignItems: "center" }}>
          <div>
            <h2 style={{ margin: 0 }}>Bank Statement &amp; Cheque Analyzer</h2>
            <p style={{ margin: "4px 0 0", color: "#475569", fontSize: "0.9rem" }}>
              Upload a synthetic bank statement or cheque image to inspect fields and transactions.
            </p>
          </div>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={handleLoadSyntheticDemo}
            disabled={loading}
          >
            <Sparkles size={16} /> Load Synthetic Demo Statement
          </button>
        </div>

        <div className="grid-2" style={{ marginTop: 18 }}>
          <div>
            <div className="form-group">
              <label htmlFor="doc-upload">Upload Statement or Cheque Image (JPEG/PNG/WEBP)</label>
              <input
                id="doc-upload"
                type="file"
                accept="image/jpeg,image/png,image/webp"
                onChange={handleFileChange}
              />
            </div>
            <div className="form-group">
              <label htmlFor="doc-question">What would you like explained?</label>
              <input
                id="doc-question"
                type="text"
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
              />
            </div>
            <button
              type="button"
              className="btn btn-primary"
              onClick={handleAnalyze}
              disabled={!selectedFile || loading}
            >
              {loading ? <Loader2 size={16} /> : <Upload size={16} />}
              {loading ? "Analyzing Document..." : "Analyze Uploaded Image"}
            </button>
            {error && <div className="alert-error">{error}</div>}
          </div>

          <div
            style={{
              border: "2px dashed #cbd5e1",
              borderRadius: 10,
              minHeight: 200,
              display: "grid",
              placeItems: "center",
              padding: 12,
              background: "#f8fafc",
            }}
          >
            {previewUrl ? (
              <img
                src={previewUrl}
                alt="Uploaded banking document preview"
                style={{ maxWidth: "100%", maxHeight: 240, borderRadius: 8 }}
              />
            ) : (
              <div className="empty-state" style={{ padding: 16 }}>
                <FileText size={32} />
                <p style={{ margin: "8px 0 0", fontSize: "0.85rem" }}>
                  Document preview will appear here
                </p>
              </div>
            )}
          </div>
        </div>
      </div>

      {result && (
        <div className="card">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <h3 style={{ margin: 0 }}>Extracted Document Fields ({result.document_type})</h3>
          </div>
          <div className="warning-box" style={{ marginBottom: 14 }}>
            <ShieldAlert size={14} style={{ verticalAlign: "middle", marginRight: 6 }} />
            {result.safety_note}
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Field Name</th>
                  <th>Observed Value</th>
                  <th>Plain-English Meaning</th>
                </tr>
              </thead>
              <tbody>
                {result.fields.map((f, idx) => (
                  <tr key={idx}>
                    <td><strong>{f.name}</strong></td>
                    <td>{f.value}</td>
                    <td>{f.meaning}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {demoStmt && (
        <div className="card">
          <h3 style={{ margin: "0 0 8px" }}>{demoStmt.title}</h3>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 16, fontSize: "0.88rem", color: "#475569" }}>
            <span><strong>Bank:</strong> {demoStmt.bank_name}</span>
            <span><strong>Account:</strong> {demoStmt.account_masked}</span>
            <span><strong>IFSC:</strong> {demoStmt.ifsc}</span>
            <span><strong>Opening:</strong> {demoStmt.opening_balance}</span>
            <span><strong>Closing:</strong> {demoStmt.closing_balance}</span>
          </div>
        </div>
      )}

      <div className="card">
        <h3 style={{ margin: "0 0 6px" }}>Extracted Transactions Table</h3>
        {activeTransactions.length === 0 ? (
          <div className="empty-state">
            No transactions loaded yet. Upload a statement image or click &ldquo;Load Synthetic Demo Statement&rdquo;.
          </div>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Description</th>
                  <th>Type</th>
                  <th>Amount</th>
                  <th>Balance</th>
                </tr>
              </thead>
              <tbody>
                {activeTransactions.map((tx, idx) => (
                  <tr key={idx}>
                    <td>{tx.date}</td>
                    <td>{tx.description}</td>
                    <td>
                      <span className={tx.type === "CREDIT" ? "badge-credit" : "badge-debit"}>
                        {tx.type}
                      </span>
                    </td>
                    <td><strong>{tx.amount}</strong></td>
                    <td>{tx.balance || "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};
