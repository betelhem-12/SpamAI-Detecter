import { useEffect, useState } from 'react';
import api from '../services/apiClient';

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get('/api/dashboard/')
      .then((res) => setData(res.data))
      .catch((err) => setError(err?.response?.data?.detail || 'Failed to load dashboard'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <p>Loading dashboard...</p>;
  if (error) return <p className="error-text">{error}</p>;
  if (!data) return <p>No data.</p>;

  const t = data.totals || {};
  return (
    <div>
      <h1 style={{ marginTop: 0 }}>Dashboard</h1>
      <div className="grid grid-4" style={{ marginBottom: 24 }}>
        <div className="card"><div className="muted">Total analyzed</div><div style={{ fontSize: 28, fontWeight: 700 }}>{t.total_messages ?? 0}</div></div>
        <div className="card"><div className="muted">Spam</div><div style={{ fontSize: 28, fontWeight: 700, color: 'var(--danger)' }}>{t.spam_count ?? 0}</div></div>
        <div className="card"><div className="muted">Legitimate</div><div style={{ fontSize: 28, fontWeight: 700, color: 'var(--success)' }}>{t.legit_count ?? 0}</div></div>
        <div className="card"><div className="muted">Spam %</div><div style={{ fontSize: 28, fontWeight: 700 }}>{t.spam_percentage ?? 0}%</div></div>
      </div>
      <div className="card">
        <h3 style={{ marginTop: 0 }}>Model status</h3>
        <p className="muted">Available: {data.model_status?.available ? 'Yes' : 'No'}</p>
        <p className="muted">Algorithm: {data.model_status?.algorithm_name || '—'}</p>
        <p className="muted">Version: {data.model_status?.model_version || '—'}</p>
      </div>
    </div>
  );
}
