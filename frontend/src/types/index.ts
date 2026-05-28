/**
 * TypeScript type definitions for the RAG Pipeline frontend.
 * Mirrors the backend Pydantic schemas for type safety.
 */

export interface Citation {
  source: string;
  content: string;
  score: number;
}

export interface TokenUsage {
  input_tokens: number;
  output_tokens: number;
  total_tokens: number;
}

export interface ChatResponse {
  id: string;
  query: string;
  answer: string;
  citations: Citation[];
  latency_ms: number;
  tokens_used: TokenUsage;
  timestamp: string;
}

export interface ChatMessage {
  id: string;
  type: 'user' | 'assistant';
  content: string;
  citations?: Citation[];
  latency_ms?: number;
  tokens_used?: TokenUsage;
  timestamp: string;
  isError?: boolean;
}

export interface HealthStatus {
  status: string;
  version: string;
  timestamp: string;
}

export interface ApiInfo {
  name: string;
  version: string;
  phase: string;
  llm_provider: string;
  llm_model: string;
  embedding_model: string;
  features: string[];
}

export interface MetricsSummary {
  total_requests: number;
  total_tokens: number;
  average_latency_ms: number;
  recent_requests: number;
}
