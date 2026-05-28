/**
 * LoadingSpinner - Animated loading indicator component.
 */

import React from 'react';

interface LoadingSpinnerProps {
  size?: number;
  color?: string;
}

export const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({
  size = 24,
  color = '#6366f1',
}) => {
  const spinnerStyle: React.CSSProperties = {
    width: size,
    height: size,
    border: `3px solid rgba(255, 255, 255, 0.1)`,
    borderTopColor: color,
    borderRadius: '50%',
    animation: 'spin 0.8s linear infinite',
    display: 'inline-block',
  };

  return <div style={spinnerStyle} />;
};
