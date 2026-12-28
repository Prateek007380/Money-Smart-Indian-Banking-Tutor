export type UserRole = "learner" | "trainer" | "admin";

export interface AuthUser {
  username: string;
  role: UserRole;
  display_name: string;
}

export interface TextTutorResponse {
  explanation: string;
  example: string;
  warning: string;
}

export interface AudioTutorResponse {
  transcript: string;
  intent: string;
  answer: string;
  understanding_score: number;
}

export interface VideoTutorResponse {
  summary: string;
  mcqs: { question: string; options: string[]; correct_answer: string }[];
  key_terms: { term: string; definition: string }[];
}

export interface DocumentField {
  name: string;
  value: string;
  meaning: string;
}

export interface ExtractedTransaction {
  date: string;
  description: string;
  type: "DEBIT" | "CREDIT" | string;
  amount: string;
  balance?: string | null;
}

export interface ImageDocumentResponse {
  document_type: string;
  fields: DocumentField[];
  transactions: ExtractedTransaction[];
  safety_note: string;
}

export interface RagSource {
  title: string;
  source_name: string;
  source_url: string;
  published_date: string;
}

export interface RetrievedChunk extends RagSource {
  chunk_id: string;
  category: string;
  text: string;
  distance?: number;
}

export interface RagQueryResponse {
  answer: string;
  sources: RagSource[];
  retrieved_chunks: RetrievedChunk[];
  retrieved_chunks_count: number;
  disclaimer: string;
}

export interface SyntheticStatement {
  id: string;
  title: string;
  bank_name: string;
  account_masked: string;
  ifsc: string;
  period: string;
  opening_balance: string;
  closing_balance: string;
  transactions: ExtractedTransaction[];
}

export interface ChatMessage {
  id: string;
  sender: "user" | "assistant";
  mode: "rag" | "tutor" | "voice" | "document";
  text: string;
  tutorData?: TextTutorResponse;
  ragData?: RagQueryResponse;
  audioData?: AudioTutorResponse;
  docData?: ImageDocumentResponse;
  error?: string;
  timestamp: string;
}
