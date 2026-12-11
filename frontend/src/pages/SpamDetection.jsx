import { useState } from 'react';
import api from '../services/apiClient';

export default function SpamDetection() {
  const [message, setMessage] = useState('');
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const analyze = async () => {
    setError('');
    setResult(null);
    if (!message.trim()) {
      setError('Please enter a message.');
      return;
    }
    setLoading(true);
    try {
      const res = await api.post('/api/detect/', { message });
      setResult(res.data);
    } catch (err) {
      const d = err?.response?.data;
      setError(d?.detail || d?.error || 'Request failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1 style={{ marginTop: 0 }}>Spam Detection</h1>
      <div className="card" style={{ maxWidth: 800 }}>
        <label className="muted">Message</label>
        <textarea
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          placeholder="Paste or type a message to analyze..."
        />
        <div className="muted" style={{ marginTop: 6 }}>Characters: {message.length}</div>
        <div style={{ display: 'flex', gap: 12, marginTop: 16 }}>
          <button className="btn btn-primary" onClick={analyze} disabled={loading}>
            {loading ? 'Analyzing...' : 'Analyze Message'}
          </button>
          <button className="btn btn-secondary" onClick={() => { setMessage(''); setResult(null); setError(''); }}>
            Clear
          </button>
        </div>
        {error && <p className="error-text" style={{ marginTop: 16 }}>{error}</p>}
        {result && (
          <div style={{ marginTop: 24, paddingTop: 16, borderTop: '1px solid var(--border)' }}>
            <h3 style={{ marginTop: 0 }}>Result: {result.label === 'SPAM' ? 'SPAM' : 'NOT SPAM (Legitimate)'}</h3>
            <p>Spam probability: <strong>{(result.spam_probability * 100).toFixed(2)}%</strong></p>
            <p>Legitimate probability: <strong>{(result.legitimate_probability * 100).toFixed(2)}%</strong></p>
            <p className="muted">Confidence (max): {(result.confidence * 100).toFixed(2)}% — this is a model estimate, not a guarantee.</p>
            <p className="muted">Model: {result.algorithm} (v{result.model_version})</p>
            {result.explanation?.available && Array.isArray(result.explanation.top_spam_indicative_terms) && result.explanation.top_spam_indicative_terms.length > 0 && (
              <div>
                <p style={{ fontWeight: 600 }}>Top indicative terms (heuristic):</p>
                <ul>
                  {result.explanation.top_spam_indicative_terms.slice(0, 8).map((t, i) => (
                    <li key={i}>{t.term}</li>
                  ))}
                </ul>
              </div>
            )}
            {result.explanation?.available === false && <p className="muted">{result.explanation.message || 'Explanation not available.'}</p>}
          </div>
        )}
      </div>
    </div>
  );
}
