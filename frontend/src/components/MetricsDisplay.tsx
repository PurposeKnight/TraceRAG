/**
 * MetricsDisplay - Shows API performance metrics.
 * Used in the sidebar or header for real-time monitoring.
 */

import React, { useState, useEffect } from 'react';
import { getMetrics } from '../services/api';
import { MetricsSummary } from '../types';

export const MetricsDisplay: React.FC = () => {
  const [metrics, setMetrics] = useState<MetricsSummary | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchMetrics = async () => {
      try {
        const data = await getMetrics();
        setMetrics(data);
        setError(null);
      } catch (err) {
        setError('Unable to fetch metrics');
      }
    };

    fetchMetrics();
    const interval = setInterval(fetchMetrics, 30000); // Refresh every 30s
    return () => clearInterval(interval);
  }, []);

  if (error) {
    return (
      <div style={styles.container}>
        <p style={styles.error}>{error}</p>
      </div>
    );
  }

  if (!metrics) {
    return (
      <div style={styles.container}>
        <p style={styles.loading}>Loading metrics...</p>
      </div>
    );
  }

  return (
    <div style={styles.container}>
      <h3 style={styles.title}>📊 API Metrics</h3>
      <div style={styles.grid}>
        <div style={styles.metricCard}>
          <span style={styles.metricValue}>{metrics.total_requests}</span>
          <span style={styles.metricLabel}>Total Requests</span>
        </div>
        <div style={styles.metricCard}>
          <span style={styles.metricValue}>{metrics.average_latency_ms.toFixed(0)}ms</span>
          <span style={styles.metricLabel}>Avg Latency</span>
        </div>
        <div style={styles.metricCard}>
          <span style={styles.metricValue}>{metrics.total_tokens.toLocaleString()}</span>
          <span style={styles.metricLabel}>Total Tokens</span>
        </div>
      </div>
    </div>
  );
};

const styles: Record<string, React.CSSProperties> = {
  container: {
    padding: '16px',
    background: 'rgba(255, 255, 255, 0.04)',
    borderRadius: '12px',
    border: '1px solid rgba(255, 255, 255, 0.1)',
  },
  title: {
    fontSize: '14px',
    fontWeight: 600,
    color: '#a1a1aa',
    margin: '0 0 12px 0',
  },
  grid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(3, 1fr)',
    gap: '12px',
  },
  metricCard: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    gap: '4px',
  },
  metricValue: {
    fontSize: '18px',
    fontWeight: 700,
    color: '#818cf8',
  },
  metricLabel: {
    fontSize: '11px',
    color: '#71717a',
    textTransform: 'uppercase' as const,
    letterSpacing: '0.05em',
  },
  error: {
    color: '#f87171',
    fontSize: '13px',
    margin: 0,
  },
  loading: {
    color: '#71717a',
    fontSize: '13px',
    margin: 0,
  },
};
