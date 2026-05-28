/**
 * API service for communicating with the RAG Pipeline backend.
 * Centralizes all HTTP calls with error handling.
 */

import axios, { AxiosInstance } from 'axios';
import { ChatResponse, HealthStatus, ApiInfo, MetricsSummary } from '../types';

const API_BASE_URL: string =
  process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging
api.interceptors.request.use((config) => {
  console.log(`[API] ${config.method?.toUpperCase()} ${config.url}`);
  return config;
});

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const message = error.response?.data?.detail || error.message;
    console.error(`[API Error] ${message}`);
    throw new Error(message);
  }
);

/**
 * Send a chat query to the RAG pipeline.
 */
export async function sendQuery(
  query: string,
  topK: number = 5
): Promise<ChatResponse> {
  const response = await api.post<ChatResponse>('/chat', {
    query,
    top_k: topK,
  });
  return response.data;
}

/**
 * Check backend health status.
 */
export async function getHealth(): Promise<HealthStatus> {
  const response = await api.get<HealthStatus>('/health');
  return response.data;
}

/**
 * Get API information and capabilities.
 */
export async function getInfo(): Promise<ApiInfo> {
  const response = await api.get<ApiInfo>('/info');
  return response.data;
}

/**
 * Get aggregated API metrics.
 */
export async function getMetrics(): Promise<MetricsSummary> {
  const response = await api.get<MetricsSummary>('/metrics');
  return response.data;
}
