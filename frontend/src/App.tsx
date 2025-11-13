import React, { useMemo, useState } from "react";
import axios from "axios";
import ScoreGauge from "./components/ScoreGauge";

type Mode = "url" | "text";

interface ScoreResponse {
  source_reliability: { score: number; explanation: string };
  factual_accuracy: { score: number; explanation: string };
  bias: { score: number; explanation: string };
  sensationalism: { score: number; explanation: string };
  content_preview: string;
  source_domain: string | null;
}

const scoreLabels: Record<keyof ScoreResponse, string> = {
  source_reliability: "Source Reliability",
  factual_accuracy: "Factual Accuracy",
  bias: "Bias",
  sensationalism: "Sensationalism",
  content_preview: "Content Preview",
  source_domain: "Source Domain"
};

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000";

const App: React.FC = () => {
  const [mode, setMode] = useState<Mode>("url");
  const [url, setUrl] = useState("");
  const [text, setText] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ScoreResponse | null>(null);

  const payload = useMemo(() => {
    if (mode === "url") {
      return { url: url.trim() || undefined };
    }
    return { text: text.trim() || undefined };
  }, [mode, url, text]);

  const canSubmit = useMemo(() => {
    if (mode === "url") {
      return Boolean(url.trim());
    }
    return text.trim().length > 0;
  }, [mode, url, text]);

  const submit = async () => {
    setError(null);
    setResult(null);
    setLoading(true);
    try {
      const response = await axios.post<ScoreResponse>(`${API_BASE}/score`, payload, {
        headers: { "Content-Type": "application/json" }
      });
      setResult(response.data);
    } catch (err) {
      if (axios.isAxiosError(err)) {
        setError(err.response?.data?.detail ?? err.message);
      } else {
        setError("Unexpected error while scoring the content");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container">
      <header className="header">
        <h1>News Credibility Scorer</h1>
        <p>Prototype tool that demonstrates how credibility signals could be surfaced.</p>
      </header>

      <section className="form-section">
        <div className="tabs" role="tablist">
          <button
            className={`tab ${mode === "url" ? "active" : ""}`}
            onClick={() => setMode("url")}
            role="tab"
            aria-selected={mode === "url"}
          >
            Score by URL
          </button>
          <button
            className={`tab ${mode === "text" ? "active" : ""}`}
            onClick={() => setMode("text")}
            role="tab"
            aria-selected={mode === "text"}
          >
            Score by Text
          </button>
        </div>

        {mode === "url" ? (
          <input
            type="text"
            placeholder="https://example.com/article"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
          />
        ) : (
          <textarea
            placeholder="Paste article text here"
            value={text}
            onChange={(e) => setText(e.target.value)}
            rows={10}
          />
        )}

        <button onClick={submit} disabled={!canSubmit || loading}>
          {loading ? "Scoring..." : "Score"}
        </button>
        {error && <div className="error" role="alert">{error}</div>}
      </section>

      {result && (
        <section className="results" aria-live="polite">
          <div className="gauges">
            <ScoreGauge
              label={scoreLabels.source_reliability}
              value={result.source_reliability.score}
              explanation={result.source_reliability.explanation}
            />
            <ScoreGauge
              label={scoreLabels.factual_accuracy}
              value={result.factual_accuracy.score}
              explanation={result.factual_accuracy.explanation}
              color="#16a34a"
            />
            <ScoreGauge
              label={scoreLabels.bias}
              value={result.bias.score}
              explanation={result.bias.explanation}
              color="#f59e0b"
            />
            <ScoreGauge
              label={scoreLabels.sensationalism}
              value={result.sensationalism.score}
              explanation={result.sensationalism.explanation}
              color="#ef4444"
            />
          </div>

          <div className="preview">
            <h3>Why?</h3>
            <p>
              Scores are deterministic placeholders. In a full system, they would incorporate
              historical source performance, corroboration, language analysis, and other
              credibility signals.
            </p>
            {result.source_domain && (
              <p>
                <strong>Source Domain:</strong> {result.source_domain}
              </p>
            )}
            <h4>Content Preview</h4>
            <pre>{result.content_preview || "No preview available."}</pre>
          </div>
        </section>
      )}
    </div>
  );
};

export default App;
