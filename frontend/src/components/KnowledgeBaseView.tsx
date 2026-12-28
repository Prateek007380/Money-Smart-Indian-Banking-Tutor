import React, { useEffect, useState } from "react";
import { BookMarked, ExternalLink, Upload, Loader2, Search } from "lucide-react";
import { ragApi } from "../services/api";
import type { RagQueryResponse, UserRole } from "../types/banking";

export const KnowledgeBaseView: React.FC<{ userRole: UserRole }> = ({ userRole }) => {
  const [sources, setSources] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [uploadStatus, setUploadStatus] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);

  const [ragQuery, setRagQuery] = useState("How do I improve my CIBIL score and get a free credit report?");
  const [ragLoading, setRagLoading] = useState(false);
  const [ragResult, setRagResult] = useState<RagQueryResponse | null>(null);

  const loadSources = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await ragApi.getSources();
      setSources(res.sources || []);
    } catch (err: any) {
      setError(err.message || "Failed to fetch official sources.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSources();
  }, []);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!ragQuery.trim()) return;
    setRagLoading(true);
    setError(null);
    try {
      setRagResult(await ragApi.ask(ragQuery, 5));
    } catch (err: any) {
      setError(err.message || "Knowledge search failed.");
    } finally {
      setRagLoading(false);
    }
  };

  const handleIngest = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const formEl = e.currentTarget;
    const formData = new FormData(formEl);
    setUploading(true);
    setUploadStatus(null);
    setError(null);
    try {
      const res = await ragApi.ingestDocument(formData);
      setUploadStatus(`Indexed ${res.chunks_indexed} chunks from ${res.file_name}.`);
      formEl.reset();
      await loadSources();
    } catch (err: any) {
      setError(err.message || "Document ingestion failed.");
    } finally {
      setUploading(false);
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
      <div className="page-hero">
        <h2>Official RBI, NPCI &amp; DICGC Knowledge Hub</h2>
        <p>
          Ask questions grounded in verified Indian banking circulars, fee schedules, and consumer
          safety booklets with full source citations.
        </p>
      </div>

      <div className="card">
        <h3 style={{ margin: "0 0 10px", display: "flex", alignItems: "center", gap: 8 }}>
          <Search size={18} color="#1d4ed8" /> Grounded Circular &amp; Rule Search
        </h3>
        <form onSubmit={handleSearch} style={{ display: "flex", gap: 8 }}>
          <input
            type="text"
            value={ragQuery}
            onChange={(e) => setRagQuery(e.target.value)}
            placeholder="Search RBI, NPCI, CIBIL, or DICGC rules..."
            style={{ flex: 1, padding: "10px 14px", borderRadius: 10, border: "1px solid #e2e8f0" }}
          />
          <button type="submit" className="btn btn-primary" disabled={ragLoading || !ragQuery.trim()}>
            {ragLoading ? <Loader2 size={16} /> : <Search size={16} />} Ask with Citations
          </button>
        </form>

        {ragResult && (
          <div style={{ marginTop: 16, padding: 16, background: "#f8fafc", borderRadius: 12, border: "1px solid #e2e8f0" }}>
            <div style={{ whiteSpace: "pre-wrap", fontSize: "0.94rem" }}>{ragResult.answer}</div>
            <div className="citations-box">
              <strong>Verified Sources:</strong>
              <div>
                {ragResult.sources.map((s, idx) => (
                  <a key={idx} href={s.source_url} target="_blank" rel="noreferrer" className="citation-chip">
                    [{idx + 1}] {s.title} ({s.published_date}) <ExternalLink size={12} />
                  </a>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>

      <div className="card">
        <h3 style={{ margin: "0 0 6px" }}>Indexed Reference Documents ({sources.length})</h3>
        {loading ? (
          <div className="empty-state">
            <Loader2 size={24} /> Loading indexed sources...
          </div>
        ) : error ? (
          <div className="alert-error">{error}</div>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Document Title</th>
                  <th>Source Authority</th>
                  <th>Category</th>
                  <th>Published</th>
                  <th>Reference</th>
                </tr>
              </thead>
              <tbody>
                {sources.map((s, idx) => (
                  <tr key={idx}>
                    <td>
                      <BookMarked size={14} style={{ marginRight: 6, verticalAlign: "middle" }} />
                      <strong>{s.title}</strong>
                    </td>
                    <td>{s.source_name}</td>
                    <td>{s.category}</td>
                    <td>{s.published_date}</td>
                    <td>
                      <a href={s.source_url} target="_blank" rel="noreferrer" className="citation-chip">
                        View <ExternalLink size={12} />
                      </a>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {(userRole === "trainer" || userRole === "admin") && (
        <div className="card">
          <h3 style={{ margin: "0 0 10px" }}>Trainer / Admin: Add New Banking Document</h3>
          <form onSubmit={handleIngest} className="grid-2">
            <div className="form-group">
              <label htmlFor="kb-file">Document File (.pdf, .txt, .md)</label>
              <input id="kb-file" name="file" type="file" accept=".pdf,.txt,.md" required />
            </div>
            <div className="form-group">
              <label htmlFor="kb-title">Document Title</label>
              <input id="kb-title" name="title" type="text" required placeholder="e.g. RBI UPI Lite Circular" />
            </div>
            <div className="form-group">
              <label htmlFor="kb-source">Source Name</label>
              <input id="kb-source" name="source_name" type="text" required defaultValue="Reserve Bank of India (RBI)" />
            </div>
            <div className="form-group">
              <label htmlFor="kb-url">Source URL</label>
              <input id="kb-url" name="source_url" type="url" required defaultValue="https://www.rbi.org.in" />
            </div>
            <div className="form-group">
              <label htmlFor="kb-date">Published Date</label>
              <input id="kb-date" name="published_date" type="date" required defaultValue="2024-01-01" />
            </div>
            <div className="form-group">
              <label htmlFor="kb-cat">Category</label>
              <input id="kb-cat" name="category" type="text" required defaultValue="upi_safety" />
            </div>
            <div>
              <button type="submit" className="btn btn-primary" disabled={uploading}>
                <Upload size={16} /> {uploading ? "Indexing..." : "Add to Knowledge Base"}
              </button>
              {uploadStatus && (
                <div style={{ marginTop: 8, color: "#16a34a", fontWeight: 600, fontSize: "0.86rem" }}>
                  {uploadStatus}
                </div>
              )}
            </div>
          </form>
        </div>
      )}
    </div>
  );
};
