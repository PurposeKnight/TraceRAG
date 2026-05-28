/**
 * Citation - Standalone citation display component.
 * Shows source info with relevance score visualization.
 */

import React from 'react';
import { Citation as CitationType } from '../types';

interface CitationProps {
  citation: CitationType;
  index: number;
}

export const Citation: React.FC<CitationProps> = ({ citation, index }) => {
  const scorePercent = Math.min(citation.score * 100, 100);

  return (
    <div style={styles.card}>
      <div style={styles.header}>
        <span style={styles.index}>[{index + 1}]</span>
        <span style={styles.source}>{citation.source}</span>
      </div>
      <p style={styles.content}>
        {citation.content.substring(0, 200)}
        {citation.content.length > 200 && '...'}
      </p>
      <div style={styles.scoreContainer}>
        <div style={styles.scoreBar}>
          <div
            style={{
              ...styles.scoreFill,
              width: `${scorePercent}%`,
            }}
          />
        </div>
        <span style={styles.scoreLabel}>{scorePercent.toFixed(0)}%</span>
      </div>
    </div>
  );
};

const styles: Record<string, React.CSSProperties> = {
  card: {
    background: 'rgba(255, 255, 255, 0.04)',
    border: '1px solid rgba(255, 255, 255, 0.1)',
    borderRadius: '8px',
    padding: '12px',
    marginBottom: '8px',
  },
  header: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
    marginBottom: '6px',
  },
  index: {
    fontSize: '11px',
    color: '#71717a',
    fontWeight: 600,
  },
  source: {
    fontSize: '12px',
    fontWeight: 600,
    color: '#818cf8',
  },
  content: {
    fontSize: '12px',
    color: '#a1a1aa',
    lineHeight: 1.5,
    margin: '0 0 8px 0',
  },
  scoreContainer: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
  },
  scoreBar: {
    flex: 1,
    height: '4px',
    background: 'rgba(255, 255, 255, 0.06)',
    borderRadius: '2px',
    overflow: 'hidden',
    maxWidth: '100px',
  },
  scoreFill: {
    height: '100%',
    background: 'linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%)',
    borderRadius: '2px',
    transition: 'width 0.5s ease',
  },
  scoreLabel: {
    fontSize: '10px',
    color: '#71717a',
    fontWeight: 500,
  },
};
