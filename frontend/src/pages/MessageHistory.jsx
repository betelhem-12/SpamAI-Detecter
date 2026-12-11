import { useEffect, useState } from 'react';
import api from '../services/apiClient';

export default function MessageHistory() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [search, setSearch] = useState('');
  const [label, setLabel] = useState('');
  const [ordering, setOrdering] = useState('-created_at');
  const [page, setPage] = useState(1);
  const [count, setCount] = useState(0);
  const pageSize = 20;

  const load = () => {
    setLoading(true);
    setError('');
    const params = new URLSearchParams();
    params.set('page', String(page));
    params.set('page_size', String(pageSize));
    params.set('ordering', ordering);
    if (label) params.set('label', label);
    if (search.trim()) params.set('search', search.trim());
    api.get(`/api/history/?${params.toString()}`)
      .then((res) => {
        setItems(res.data.results || []);
        setCount(res.data.count || 0);
      })
      .catch((err) => setError(err?.response?.data?.detail || 'Failed to load history'))
      .finally(() => setLoading(false));
  };

  useEffect(() => { load(); }, [page, label, ordering]);

  const applySearch = (e) => {
    e.preventDefault();
    setPage(1);
    load();
  };

  const remove = async (id) => {
    if (!confirm('Delete this record?')) return;
    try {
      await api.delete(`/api/history/${id}/delete/`);
      load();
    } catch (err) {
      if (err?.response?.status === 401 || err?.response?.status === 403) {
        alert('Admin login required. Go to Admin Login and sign in.');
      } else {
        alert(err?.response?.data?.detail || 'Delete failed.');
      }
    }
  };

  const clearAll = async () => {
    if (!confirm('Clear ALL history? This cannot be undone.')) return;
    try {
      await api.post('/api/history/clear/');
      setPage(1);
      load();
    } catch (err) {
      if (err?.response?.status === 401 || err?.response?.status === 403) {
        alert('Admin login required. Go to Admin Login and sign in.');
      } else {
        alert(err?.response?.data?.detail || 'Clear failed.');
      }
    }
  };

  const totalPages = Math.max(1, Math.ceil(count / pageSize));

  return (
    <div>
      <h1 style={{ marginTop: 0 }}>Message History</h1>
      <div className="card" style={{ marginBottom: 16 }}>
        <form onSubmit={applySearch} style={{ display: 'flex', flexWrap: 'wrap', gap: 12, alignItems: 'end' }}>
          <div>
            <label className="muted">Search</label>
            <input className="input" value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Text contains..." />
          </div>
          <div>
            <label className="muted">Label</label>
            <select className="input" value={label} onChange={(e) => { setLabel(e.target.value); setPage(1); }}>
              <option value="">All</option>
              <option value="SPAM">SPAM</option>
              <option value="NOT_SPAM">NOT_SPAM</option>
            </select>
          </div>
          <div>
            <label className="muted">Sort</label>
            <select className="input" value={ordering} onChange={(e) => { setOrdering(e.target.value); setPage(1); }}>
              <option value="-created_at">Newest first</option>
              <option value="created_at">Oldest first</option>
            </select>
          </div>
          <button className="btn btn-secondary" type="submit">Apply search</button>
          <button className="btn btn-secondary" type="button" onClick={clearAll}>Clear all (admin)</button>
        </form>
      </div>
      {loading && <p>Loading...</p>}
      {error && <p className="error-text">{error}</p>}
      {!loading && !error && items.length === 0 && <p className="muted">No history found.</p>}
      {!loading && items.length > 0 && (
        <>
          <div className="card" style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse' }}>
              <thead>
                <tr style={{ textAlign: 'left', borderBottom: '1px solid var(--border)' }}>
                  <th style={{ padding: '8px' }}>Time</th>
                  <th style={{ padding: '8px' }}>Label</th>
                  <th style={{ padding: '8px' }}>Spam %</th>
                  <th style={{ padding: '8px' }}>Message</th>
                  <th style={{ padding: '8px' }}></th>
                </tr>
              </thead>
              <tbody>
                {items.map((it) => (
                  <tr key={it.id} style={{ borderBottom: '1px solid var(--border)' }}>
                    <td style={{ padding: '8px', whiteSpace: 'nowrap' }}>{new Date(it.created_at).toLocaleString()}</td>
                    <td style={{ padding: '8px' }}>{it.label}</td>
                    <td style={{ padding: '8px' }}>{(it.spam_probability * 100).toFixed(1)}%</td>
                    <td style={{ padding: '8px', maxWidth: 400 }}>{String(it.message_text).slice(0, 120)}{String(it.message_text).length > 120 ? '…' : ''}</td>
                    <td style={{ padding: '8px' }}><button className="btn btn-secondary" onClick={() => remove(it.id)}>Delete</button></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div style={{ display: 'flex', gap: 12, alignItems: 'center', marginTop: 16 }}>
            <button className="btn btn-secondary" disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>Previous</button>
            <span className="muted">Page {page} of {totalPages} ({count} total)</span>
            <button className="btn btn-secondary" disabled={page >= totalPages} onClick={() => setPage((p) => p + 1)}>Next</button>
          </div>
        </>
      )}
    </div>
  );
}
