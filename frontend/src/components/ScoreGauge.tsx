import React from "react";

interface ScoreGaugeProps {
  label: string;
  value: number;
  explanation: string;
  color?: string;
}

const DEFAULT_COLOR = "#2563eb";

const ScoreGauge: React.FC<ScoreGaugeProps> = ({ label, value, explanation, color = DEFAULT_COLOR }) => {
  const clamped = Math.min(100, Math.max(0, value));

  return (
    <div className="gauge-card" aria-label={`${label} score`}
    >
      <h3>{label}</h3>
      <p style={{ fontSize: "2rem", fontWeight: 700 }}>{clamped}</p>
      <div className="progress-track">
        <div
          className="progress-bar"
          style={{ width: `${clamped}%`, background: color }}
          role="progressbar"
          aria-valuenow={clamped}
          aria-valuemin={0}
          aria-valuemax={100}
        />
      </div>
      <p style={{ marginTop: "0.75rem", fontSize: "0.9rem", color: "#475569" }}>{explanation}</p>
    </div>
  );
};

export default ScoreGauge;
