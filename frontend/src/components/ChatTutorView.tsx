import React, { useEffect, useRef, useState } from "react";
import {
  Send,
  Mic,
  Square,
  Paperclip,
  BookOpen,
  AlertTriangle,
  ChevronDown,
  ChevronUp,
  ExternalLink,
  Loader2,
  Sparkles,
  ShieldCheck,
  FileText,
  Landmark,
  ArrowUpRight,
  Copy,
  Check,
} from "lucide-react";
import { WelcomeVisual } from "./WelcomeVisual";
import { ragApi, tutorApi } from "../services/api";
import type { ChatMessage } from "../types/banking";

const SUGGESTED_QUESTIONS = [
  { text: "Explain how UPI works.", icon: ShieldCheck },
  { text: "Help me understand my bank statement.", icon: FileText },
  { text: "How does EMI work?", icon: Landmark },
  { text: "Explain fixed deposits in simple English.", icon: BookOpen },
];

function AnswerText({ text }: { text: string }) {
  const inline = (line: string) => line.split(/(\*\*[^*]+\*\*)/g).map((part, i) =>
    part.startsWith("**") && part.endsWith("**")
      ? <strong key={i}>{part.slice(2, -2)}</strong>
      : <React.Fragment key={i}>{part}</React.Fragment>
  );
  return <div className="answer-text">{text.split("\n").map((raw, i) => {
    const line = raw.trim();
    if (!line) return null;
    const heading = line.match(/^#{1,6}\s+(.+)$/);
    if (heading) return <h4 key={i}>{inline(heading[1])}</h4>;
    const bullet = line.match(/^[-*]\s+(.+)$/);
    if (bullet) return <div className="answer-bullet" key={i}><span aria-hidden="true">•</span><span>{inline(bullet[1])}</span></div>;
    return <p key={i}>{inline(line)}</p>;
  })}</div>;
}

function chatErrorMessage(error: string) {
  if (/503|UNAVAILABLE|high demand/i.test(error)) return "The tutor service is busy right now. Please try again in a moment.";
  if (/429|RESOURCE_EXHAUSTED/i.test(error)) return "The tutor has reached its request limit. Please try again later.";
  if (/failed to fetch|networkerror|network request failed/i.test(error)) return "Could not connect to the tutor. Check that the backend is running and try again.";
  return error.length > 240 || error.includes("{'error'") ? "The tutor could not complete this request. Please try again." : error;
}

export const ChatTutorView: React.FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [mode, setMode] = useState<"rag" | "tutor">("rag");
  const [loading, setLoading] = useState(false);
  const [recording, setRecording] = useState(false);
  const [expandedRefs, setExpandedRefs] = useState<Record<string, boolean>>({});
  const [copyStatus, setCopyStatus] = useState<Record<string, string>>({});

  const messagesRef = useRef<HTMLDivElement | null>(null);
  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);

  useEffect(() => {
    if (messagesRef.current && messages.length) {
      messagesRef.current.scrollTop = messagesRef.current.scrollHeight;
    }
  }, [messages, loading]);

  const copyAnswer = async (id: string, text: string) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopyStatus(prev => ({ ...prev, [id]: "Copied" }));
    } catch {
      setCopyStatus(prev => ({ ...prev, [id]: "Copy unavailable" }));
    }
  };

  const addMessage = (msg: ChatMessage) =>
    setMessages((prev) => [...prev, msg]);

  const sendTextQuestion = async (questionText: string) => {
    const trimmed = questionText.trim();
    if (!trimmed || loading) return;

    addMessage({
      id: `u_${Date.now()}`,
      sender: "user",
      mode,
      text: trimmed,
      timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
    });
    setInput("");
    setLoading(true);

    try {
      if (mode === "rag") {
        const ragData = await ragApi.ask(trimmed, 5);
        addMessage({
          id: `a_${Date.now()}`,
          sender: "assistant",
          mode: "rag",
          text: ragData.answer,
          ragData,
          timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
        });
      } else {
        const tutorData = await tutorApi.askText(trimmed, "simple");
        addMessage({
          id: `a_${Date.now()}`,
          sender: "assistant",
          mode: "tutor",
          text: tutorData.explanation,
          tutorData,
          timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
        });
      }
    } catch (err: any) {
      addMessage({
        id: `e_${Date.now()}`,
        sender: "assistant",
        mode,
        text: "",
        error: err.message || "Failed to get response from backend.",
        timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
      });
    } finally {
      setLoading(false);
    }
  };

  const handleToggleRecording = async () => {
    if (recording && mediaRecorderRef.current) {
      mediaRecorderRef.current.stop();
      setRecording(false);
      return;
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream);
      audioChunksRef.current = [];
      recorder.ondataavailable = (e) => {
        if (e.data.size > 0) audioChunksRef.current.push(e.data);
      };
      recorder.onstop = async () => {
        stream.getTracks().forEach((t) => t.stop());
        const blob = new Blob(audioChunksRef.current, { type: "audio/webm" });
        addMessage({
          id: `u_${Date.now()}`,
          sender: "user",
          mode: "voice",
          text: "Sent a voice question (audio recording)",
          timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
        });
        setLoading(true);
        try {
          const audioData = await tutorApi.askAudio(blob, "chat_voice.webm");
          addMessage({
            id: `a_${Date.now()}`,
            sender: "assistant",
            mode: "voice",
            text: audioData.answer,
            audioData,
            timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
          });
        } catch (err: any) {
          addMessage({
            id: `e_${Date.now()}`,
            sender: "assistant",
            mode: "voice",
            text: "",
            error: err.message || "Voice analysis failed.",
            timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
          });
        } finally {
          setLoading(false);
        }
      };
      mediaRecorderRef.current = recorder;
      recorder.start();
      setRecording(true);
    } catch {
      addMessage({
        id: `e_${Date.now()}`,
        sender: "assistant",
        mode: "voice",
        text: "",
        error: "Microphone access denied or unavailable in browser. Use Voice Tutor tab to upload audio.",
        timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
      });
    }
  };

  const handleAttachment = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    e.target.value = "";

    if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
      addMessage({
        id: `e_${Date.now()}`,
        sender: "assistant",
        mode: "document",
        text: "",
        error: "Only JPEG, PNG, or WEBP document images are supported here.",
        timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
      });
      return;
    }

    addMessage({
      id: `u_${Date.now()}`,
      sender: "user",
      mode: "document",
      text: `Uploaded document image: ${file.name}`,
      timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
    });
    setLoading(true);
    try {
      const docData = await tutorApi.analyzeDocumentImage(
        file,
        "Explain the key fields and transactions in this banking document."
      );
      addMessage({
        id: `a_${Date.now()}`,
        sender: "assistant",
        mode: "document",
        text: `Analyzed ${docData.document_type} (${docData.fields.length} fields, ${docData.transactions.length} transactions).`,
        docData,
        timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
      });
    } catch (err: any) {
      addMessage({
        id: `e_${Date.now()}`,
        sender: "assistant",
        mode: "document",
        text: "",
        error: err.message || "Document analysis failed.",
        timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
      });
    } finally {
      setLoading(false);
    }
  };

  const composer = (
    <form className="chat-input-bar" onSubmit={(e) => {
      e.preventDefault();
      sendTextQuestion(input);
    }}>
      <textarea
        rows={1}
        value={input}
        onChange={(e) => setInput(e.target.value)}
        onInput={(e) => {
          const el = e.currentTarget;
          el.style.height = "auto";
          el.style.height = Math.min(el.scrollHeight, 144) + "px";
        }}
        onKeyDown={(e) => {
          if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
            e.preventDefault();
            sendTextQuestion(input);
          }
        }}
        placeholder={messages.length ? "Ask your banking question here..." : "Ask me anything about banking, UPI, loans or your bank statement..."}
        aria-label="Chat question input"
        disabled={loading}
      />
      <div className="composer-tools">
        <input ref={fileInputRef} type="file" accept="image/jpeg,image/png,image/webp"
          style={{ display: "none" }} onChange={handleAttachment} />
        <button type="button" className="icon-btn" title="Attach statement or cheque image"
          aria-label="Attach document image" onClick={() => fileInputRef.current?.click()} disabled={loading}>
          <Paperclip size={18} />
        </button>
        <button type="button" className={`icon-btn ${recording ? "recording" : ""}`}
          title={recording ? "Stop recording" : "Ask by voice"}
          aria-label={recording ? "Stop voice recording" : "Start voice recording"}
          onClick={handleToggleRecording} disabled={loading}>
          {recording ? <Square size={16} /> : <Mic size={18} />}
        </button>
        {recording && <span className="recording-label" role="status">Recording</span>}
        <button type="submit" className="btn btn-primary send-btn" disabled={loading || !input.trim()}>
          <Send size={16} /> Send
        </button>
      </div>
    </form>
  );

  return (
    <div className={`chat-wrapper ${messages.length ? "has-messages" : "is-welcome"}`}>
      <div className="chat-header">
        <div>
          <strong>Banking Tutor</strong>
          <div className="chat-header-caption">Choose how to answer your question</div>
        </div>
        <div className="mode-tabs" role="tablist" aria-label="Tutor Answer Mode">
          <button
            type="button"
            className={`mode-tab ${mode === "rag" ? "active" : ""}`}
            onClick={() => setMode("rag")}
          >
            Official RBI &amp; NPCI Answers
          </button>
          <button
            type="button"
            className={`mode-tab ${mode === "tutor" ? "active" : ""}`}
            onClick={() => setMode("tutor")}
          >
            Simple Step-by-Step Tutor
          </button>
        </div>
      </div>

      <div className="chat-messages" ref={messagesRef}>
        {messages.length === 0 ? (
          <div className="welcome-box">
            <section className="welcome-hero">
              <div className="welcome-copy">
                <div className="welcome-eyebrow"><Sparkles size={15} /> AI banking companion</div>
                <h2>Your Money. Your Knowledge. Your Confidence.</h2>
                <p>Understand banking, make sense of your statements and stay safer with your personal AI banking tutor.</p>
              </div>
              <WelcomeVisual />
            </section>
            {composer}
            <div className="suggestions-heading"><h3>Explore a question</h3><span>Quick prompts</span></div>
            <div className="suggestions-grid">
              {SUGGESTED_QUESTIONS.map(({ text: q, icon: Icon }, index) => (
                <button
                  key={q}
                  type="button"
                  className="suggestion-card"
                  onClick={() => sendTextQuestion(q)}
                >
                  <span className={`suggestion-icon ${index % 3 === 1 ? "warm" : ""}`}><Icon size={19} /></span>
                  <span>{q}</span><ArrowUpRight className="suggestion-arrow" size={15} />
                </button>
              ))}
            </div>
          </div>
        ) : (
          messages.map((m) => (
            <div key={m.id} className={`bubble-row ${m.sender}`}>
              <div className="bubble">
                {m.error ? (
                  <div className="alert-error" style={{ marginTop: 0 }}>
                    {chatErrorMessage(m.error)}
                  </div>
                ) : (
                  <>
                    {m.sender === "assistant" ? <AnswerText text={m.text} /> : <div style={{ whiteSpace: "pre-wrap" }}>{m.text}</div>}

                    {m.tutorData && (
                      <>
                        <div style={{ marginTop: 10, fontSize: "0.86rem" }}>
                          <strong>Example:</strong> {m.tutorData.example}
                        </div>
                        <div className="warning-box">
                          <AlertTriangle size={14} style={{ verticalAlign: "middle", marginRight: 6 }} />
                          <strong>Safety Note:</strong> {m.tutorData.warning}
                        </div>
                      </>
                    )}

                    {m.audioData && (
                      <div style={{ marginTop: 10, fontSize: "0.84rem", color: "#334155" }}>
                        <div><strong>Transcript:</strong> &ldquo;{m.audioData.transcript}&rdquo;</div>
                        <div>
                          <strong>Intent:</strong> {m.audioData.intent} &bull;{" "}
                          <strong>Clarity Score:</strong> {m.audioData.understanding_score}/100
                        </div>
                      </div>
                    )}

                    {m.docData && (
                      <div style={{ marginTop: 10, fontSize: "0.84rem" }}>
                        {m.docData.fields.map((f, i) => (
                          <div key={i} style={{ marginBottom: 4 }}>
                            <strong>{f.name}:</strong> {f.value} — <em>{f.meaning}</em>
                          </div>
                        ))}
                      </div>
                    )}

                    {m.ragData && (
                      <div className="citations-box">
                        <div>
                          <strong>Sources ({m.ragData.sources.length}):</strong>
                        </div>
                        <div>
                          {m.ragData.sources.map((s, idx) => (
                            <a
                              key={idx}
                              href={s.source_url}
                              target="_blank"
                              rel="noreferrer"
                              className="citation-chip"
                            >
                              [{idx + 1}] {s.title} ({s.published_date}) <ExternalLink size={12} />
                            </a>
                          ))}
                        </div>
                        <button
                          type="button"
                          className="btn btn-secondary"
                          style={{ marginTop: 8, padding: "4px 10px", fontSize: "0.78rem" }}
                          onClick={() =>
                            setExpandedRefs((prev) => ({ ...prev, [m.id]: !prev[m.id] }))
                          }
                        >
                          {expandedRefs[m.id] ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
                          {expandedRefs[m.id]
                            ? "Hide Retrieved Chunks"
                            : `Show ${m.ragData.retrieved_chunks_count} Retrieved Chunks`}
                        </button>
                        {expandedRefs[m.id] && (
                          <div style={{ marginTop: 8, display: "flex", flexDirection: "column", gap: 6 }}>
                            {m.ragData.retrieved_chunks.map((c) => (
                              <div
                                key={c.chunk_id}
                                style={{
                                  padding: 8,
                                  background: "#fff",
                                  border: "1px solid #e2e8f0",
                                  borderRadius: 6,
                                  fontSize: "0.8rem",
                                }}
                              >
                                <strong>{c.title}</strong> ({c.category})
                                <div style={{ color: "#475569", marginTop: 2 }}>{c.text}</div>
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    )}
                  </>
                )}
              </div>
              <span style={{ fontSize: "0.72rem", color: "#64748b", marginTop: 4 }}>
                {m.timestamp}
              </span>
              {m.sender === "assistant" && !m.error && m.text && (
                <button type="button" className="copy-answer" onClick={() => copyAnswer(m.id, m.text)}>
                  {copyStatus[m.id] === "Copied" ? <Check size={14} /> : <Copy size={14} />}
                  {copyStatus[m.id] || "Copy answer"}
                </button>
              )}
            </div>
          ))
        )}

        {loading && (
          <div className="bubble-row assistant">
            <div className="bubble" style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <Loader2 size={16} className="spin" /> Thinking...
            </div>
          </div>
        )}
      </div>

      {messages.length > 0 && composer}
    </div>
  );
};
