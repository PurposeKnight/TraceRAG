/**
 * ChatInterface - Main chat component for the RAG Pipeline.
 * Handles message display, user input, citations, and performance metrics.
 */

import React, { useState, useRef, useEffect } from 'react';
import { getHealth, sendQuery } from '../services/api';
import { ChatMessage, ChatResponse } from '../types';
import './ChatInterface.css';

export const ChatInterface: React.FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [backendStatus, setBackendStatus] = useState<'checking' | 'online' | 'offline'>('checking');
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Focus input on mount
  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  useEffect(() => {
    let active = true;
    const checkBackend = async () => {
      try {
        await getHealth();
        if (active) setBackendStatus('online');
      } catch {
        if (active) setBackendStatus('offline');
      }
    };

    checkBackend();
    const interval = window.setInterval(checkBackend, 30000);
    return () => {
      active = false;
      window.clearInterval(interval);
    };
  }, []);

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || loading) return;

    const userMessage: ChatMessage = {
      id: `user-${Date.now()}`,
      type: 'user',
      content: input,
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMessage]);
    const currentQuery = input;
    setInput('');
    setLoading(true);

    try {
      const response: ChatResponse = await sendQuery(currentQuery);

      const assistantMessage: ChatMessage = {
        id: response.id,
        type: 'assistant',
        content: response.answer,
        citations: response.citations,
        latency_ms: response.latency_ms,
        tokens_used: response.tokens_used,
        timestamp: response.timestamp,
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error: any) {
      const errorMessage: ChatMessage = {
        id: `error-${Date.now()}`,
        type: 'assistant',
        content: `Error: ${error.message || 'Could not get response. Check backend connection.'}`,
        timestamp: new Date().toISOString(),
        isError: true,
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
      inputRef.current?.focus();
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage(e as any);
    }
  };

  const clearChat = () => {
    setMessages([]);
  };

  return (
    <div className="chat-container">
      {/* Header */}
      <header className="chat-header">
        <div className="header-content">
          <div className="header-left">
            <div className="logo-icon">
              <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
              </svg>
            </div>
            <div>
              <h1>TraceRAG</h1>
              <span className="version-badge">Grounded knowledge workspace</span>
            </div>
          </div>
          <div className="header-right">
            <div className={`status-indicator ${backendStatus}`}>
              <span className="status-dot"></span>
              <span className="status-text">
                {backendStatus === 'checking' ? 'Connecting' : backendStatus === 'online' ? 'Backend online' : 'Backend offline'}
              </span>
            </div>
            {messages.length > 0 && (
              <button className="clear-btn" onClick={clearChat} title="Clear chat">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <polyline points="3,6 5,6 21,6"></polyline>
                  <path d="M19,6v14a2,2,0,0,1-2,2H7a2,2,0,0,1-2-2V6m3,0V4a2,2,0,0,1,2-2h4a2,2,0,0,1,2,2v2"></path>
                </svg>
              </button>
            )}
          </div>
        </div>
      </header>

      {/* Messages */}
      <div className="messages-container">
        {messages.length === 0 && (
          <div className="welcome-section">
            <div className="welcome-icon">
              <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
                <circle cx="12" cy="12" r="10" />
                <path d="M8 14s1.5 2 4 2 4-2 4-2" />
                <line x1="9" y1="9" x2="9.01" y2="9" />
                <line x1="15" y1="9" x2="15.01" y2="9" />
              </svg>
            </div>
            <p className="welcome-eyebrow">PRIVATE KNOWLEDGE SEARCH</p>
            <h2>Ask your documents anything.</h2>
            <p className="welcome-subtitle">
              Get concise, grounded answers with the exact sources that informed every response.
            </p>
            <div className="feature-grid">
              <div className="feature-card">
                <span className="feature-number">01</span>
                <strong>Retrieve</strong>
                <span>Semantic search across your indexed documents.</span>
              </div>
              <div className="feature-card">
                <span className="feature-number">02</span>
                <strong>Reason</strong>
                <span>Answers stay anchored to retrieved context.</span>
              </div>
              <div className="feature-card">
                <span className="feature-number">03</span>
                <strong>Verify</strong>
                <span>Inspect citations, relevance, latency, and tokens.</span>
              </div>
            </div>
            <div className="suggestion-chips">
              {[
                'What is RAG?',
                'Explain vector embeddings',
                'How does MongoDB Vector Search work?',
                'What are RAGAS evaluation metrics?',
              ].map((suggestion) => (
                <button
                  key={suggestion}
                  className="suggestion-chip"
                  onClick={() => {
                    setInput(suggestion);
                    inputRef.current?.focus();
                  }}
                >
                  {suggestion}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((message) => (
          <div
            key={message.id}
            className={`message-wrapper ${message.type === 'user' ? 'user-wrapper' : 'assistant-wrapper'}`}
          >
            {message.type === 'assistant' && (
              <div className="avatar assistant-avatar">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M12 2L2 7l10 5 10-5-10-5z" />
                  <path d="M2 17l10 5 10-5" />
                  <path d="M2 12l10 5 10-5" />
                </svg>
              </div>
            )}
            <div
              className={`message ${message.type}-message ${message.isError ? 'error-message' : ''}`}
            >
              <div className="message-content">{message.content}</div>

              {message.type === 'assistant' && !message.isError && (
                <div className="message-metadata">
                  <div className="meta-item latency">
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <circle cx="12" cy="12" r="10" />
                      <polyline points="12,6 12,12 16,14" />
                    </svg>
                    {message.latency_ms?.toFixed(0)}ms
                  </div>
                  <div className="meta-item tokens">
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <polyline points="4,7 4,4 20,4 20,7" />
                      <line x1="9" y1="20" x2="15" y2="20" />
                      <line x1="12" y1="4" x2="12" y2="20" />
                    </svg>
                    {message.tokens_used?.total_tokens || 0} tokens
                  </div>
                </div>
              )}

              {message.citations && message.citations.length > 0 && (
                <div className="citations-section">
                  <div className="citations-header">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20" />
                      <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z" />
                    </svg>
                    Sources
                  </div>
                  {message.citations.map((citation, idx) => (
                    <div key={idx} className="citation-card">
                      <div className="citation-source">{citation.source}</div>
                      <p className="citation-content">
                        {citation.content.substring(0, 150)}
                        {citation.content.length > 150 && '...'}
                      </p>
                      <div className="citation-score">
                        <div className="score-bar">
                          <div
                            className="score-fill"
                            style={{ width: `${Math.min(citation.score * 100, 100)}%` }}
                          />
                        </div>
                        <span className="score-label">
                          {(citation.score * 100).toFixed(0)}% relevant
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
            {message.type === 'user' && (
              <div className="avatar user-avatar">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" />
                  <circle cx="12" cy="7" r="4" />
                </svg>
              </div>
            )}
          </div>
        ))}

        {loading && (
          <div className="message-wrapper assistant-wrapper">
            <div className="avatar assistant-avatar">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M12 2L2 7l10 5 10-5-10-5z" />
                <path d="M2 17l10 5 10-5" />
                <path d="M2 12l10 5 10-5" />
              </svg>
            </div>
            <div className="message assistant-message loading-message">
              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
              <p className="thinking-text">Searching documents & generating response...</p>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <form onSubmit={handleSendMessage} className="input-section">
        <div className="input-wrapper">
          <input
            ref={inputRef}
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask a question about your documents..."
            disabled={loading}
            className="chat-input"
            id="chat-input"
            autoComplete="off"
          />
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className="send-button"
            id="send-button"
          >
            {loading ? (
              <div className="btn-spinner"></div>
            ) : (
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <line x1="22" y1="2" x2="11" y2="13" />
                <polygon points="22,2 15,22 11,13 2,9" />
              </svg>
            )}
          </button>
        </div>
        <p className="input-hint">
          Press Enter to send · TraceRAG v0.1.0
        </p>
      </form>
    </div>
  );
};
