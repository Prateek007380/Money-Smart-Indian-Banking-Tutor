import type {
  AudioTutorResponse,
  AuthUser,
  ImageDocumentResponse,
  RagQueryResponse,
  SyntheticStatement,
  TextTutorResponse,
  UserRole,
  VideoTutorResponse,
} from "../types/banking";

const STORAGE_ACCESS = "ms_access_token";
const STORAGE_REFRESH = "ms_refresh_token";
const STORAGE_USER = "ms_user";

export function getStoredAuth(): { token: string | null; user: AuthUser | null } {
  const token = localStorage.getItem(STORAGE_ACCESS);
  const rawUser = localStorage.getItem(STORAGE_USER);
  return {
    token,
    user: rawUser ? (JSON.parse(rawUser) as AuthUser) : null,
  };
}

export function clearAuth(): void {
  localStorage.removeItem(STORAGE_ACCESS);
  localStorage.removeItem(STORAGE_REFRESH);
  localStorage.removeItem(STORAGE_USER);
}

async function refreshAccessToken(): Promise<string | null> {
  const refresh = localStorage.getItem(STORAGE_REFRESH);
  if (!refresh) return null;
  const res = await fetch("/auth/refresh", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token: refresh }),
  });
  if (!res.ok) {
    clearAuth();
    return null;
  }
  const data = await res.json();
  localStorage.setItem(STORAGE_ACCESS, data.access_token);
  return data.access_token;
}

async function apiFetch<T>(url: string, options: RequestInit = {}): Promise<T> {
  let token = localStorage.getItem(STORAGE_ACCESS);
  const headers = new Headers(options.headers || {});
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  let res = await fetch(url, { ...options, headers });
  if (res.status === 401 && localStorage.getItem(STORAGE_REFRESH)) {
    const newToken = await refreshAccessToken();
    if (newToken) {
      headers.set("Authorization", `Bearer ${newToken}`);
      res = await fetch(url, { ...options, headers });
    }
  }

  const contentType = res.headers.get("content-type") || "";
  const body = contentType.includes("application/json")
    ? await res.json()
    : { detail: await res.text() };

  if (!res.ok) {
    throw new Error(body.detail || body.error || `Request failed (${res.status})`);
  }
  return body as T;
}

export const authApi = {
  async login(username: string, password: string): Promise<{ access_token: string; user: AuthUser }> {
    const res = await fetch("/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Login failed");
    localStorage.setItem(STORAGE_ACCESS, data.access_token);
    localStorage.setItem(STORAGE_REFRESH, data.refresh_token);
    localStorage.setItem(STORAGE_USER, JSON.stringify(data.user));
    return data;
  },

  async signup(username: string, password: string, role: UserRole, displayName: string) {
    const res = await fetch("/auth/signup", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password, role, display_name: displayName }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Signup failed");
    return data;
  },
};

export const tutorApi = {
  askText(question: string, language_level = "simple") {
    return apiFetch<TextTutorResponse>("/api/m1/text", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, language_level }),
    });
  },

  askAudio(file: Blob, filename = "voice_question.webm") {
    const form = new FormData();
    form.append("file", file, filename);
    return apiFetch<AudioTutorResponse>("/api/m1/audio", {
      method: "POST",
      body: form,
    });
  },

  analyzeVideo(file: File) {
    const form = new FormData();
    form.append("file", file);
    return apiFetch<VideoTutorResponse>("/api/m1/video", {
      method: "POST",
      body: form,
    });
  },

  analyzeDocumentImage(file: File, question: string) {
    const form = new FormData();
    form.append("file", file);
    form.append("question", question);
    return apiFetch<ImageDocumentResponse>("/api/m1/image", {
      method: "POST",
      body: form,
    });
  },
};

export const ragApi = {
  ask(question: string, top_k = 5, category?: string) {
    return apiFetch<RagQueryResponse>("/api/m3/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, top_k, category: category || null }),
    });
  },
  getSources() {
    return apiFetch<{ sources: any[] }>("/api/m3/sources");
  },
  ingestDocument(formData: FormData) {
    return apiFetch<{ status: string; file_name: string; chunks_indexed: number }>(
      "/api/m3/ingest",
      { method: "POST", body: formData }
    );
  },
};

export const mlLabApi = {
  classifyProduct(query: string) {
    return apiFetch<{ predicted_product: string; confidence: number; all_scores: Record<string, number> }>(
      "/api/m2/classify",
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query }),
      }
    );
  },
  generateScenario(product: string, temperature: number, top_k: number, top_p: number) {
    return apiFetch<{ product: string; scenario: string }>(
      "/api/m2/generate-scenario",
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ product, temperature, top_k, top_p }),
      }
    );
  },
  summarizeTerms(terms_text: string) {
    return apiFetch<{ summary: string }>("/api/m2/summarize-terms", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ terms_text }),
    });
  },
  getM2Metrics() {
    return apiFetch<any>("/api/m2/metrics");
  },
  getM4Status() {
    return apiFetch<any>("/api/m4/status");
  },
  askM4Offline(question: string) {
    return apiFetch<{ question: string; answer: string; source: string }>("/api/m4/feedback", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
  },
  getDemoStatements() {
    return apiFetch<{ statements: SyntheticStatement[] }>("/api/demo/statements");
  },
};
