import { useEffect, useState } from 'react';
import api from '../services/apiClient';

export default function DatasetManagement() {
  const [token, setToken] = useState(localStorage.getItem('sg_admin_token') || '');
  const [datasets, setDatasets] = useState([]);
  const [file, setFile] = useState(null);
  const [msg, setMsg] = useState('');
  const [err, setErr] = useState('');
  const [loading, setLoading] = useState(false);

  const saveToken = (v) => {
    setToken(v);
    localStorage.setItem('sg_admin_token', v);
  };

  const loadDatasets = async () => {
    setErr('');
    try {
      const res = await api.get('/api/datasets/');
      setDatasets(res.data.results || []);
    } catch (e) {
      setDatasets([]);
      if (e?.response?.status === 401 || e?.response?.status === 403) {
        setErr('Admin login required. Go to Admin Login and sign in.');
      } else {
        setErr(e?.response?.data?.detail || 'Failed to load datasets.');
      }
    }
  };

  useEffect(() => { if (token) loadDatasets(); }, []);

  const upload = async (e) => {
    e.preventDefault();
    setMsg(''); setErr('');
    if (!file) { setErr('Choose a file first.'); return; }
    setLoading(true);
    try {
      const fd = new FormData();
      fd.append('file', file);
      const res = await api.post('/api/datasets/upload/', fd, { headers: { 'Content-Type': 'multipart/form-data' } });
      setMsg(`Uploaded: ${res.data.original_filename} (${res.data.row_count} rows).`);
      setFile(null);
      loadDatasets();
    } catch (e) {
      if (e?.response?.status === 401 || e?.response?.status === 403) {
        setErr('Admin login required. Go to Admin Login and sign in.');
      } else {
        setErr(e?.response?.data?.detail || 'Upload failed.');
      }
    } finally {
      setLoading(false);
    }
  };

  const train = async (id) => {
    setMsg(''); setErr('');
    setLoading(true);
    try {
      const res = await api.post('/api/datasets/train/', { dataset_id: id });
      setMsg(`Training complete. Version: ${res.data.model_version}, Algo: ${res.data.algorithm_name}`);
    } catch (e) {
      if (e?.response?.status === 401 || e?.response?.status === 403) {
        setErr('Admin login required. Go to Admin Login and sign in.');
      } else {
        setErr(e?.response?.data?.detail || 'Training failed.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1 style={{ marginTop: 0 }}>Dataset Management (Admin)</h1>
      <div className="card" style={{ marginBottom: 16 }}>
        <label className="muted">Admin token (stored in browser)</label>
        <input className="input" value={token} onChange={(e) => saveToken(e.target.value)} placeholder="Paste DRF token" />
        <button className="btn btn-secondary" style={{ marginTop: 8 }} onClick={loadDatasets}>Load datasets</button>
      </div>
      <div className="card" style={{ marginBottom: 16 }}>
        <h3 style={{ marginTop: 0 }}>Upload UCI SMS dataset (.txt/.zip)</h3>
        <form onSubmit={upload}>
          <input type="file" onChange={(e) => setFile(e.target.files?.[0] || null)} />
          <div style={{ marginTop: 12 }}>
            <button className="btn btn-primary" type="submit" disabled={loading}>Upload & Validate</button>
          </div>
        </form>
      </div>
      {msg && <p className="success-text">{msg}</p>}
      {err && <p className="error-text">{err}</p>}
      <div className="card">
        <h3 style={{ marginTop: 0 }}>Uploaded datasets</h3>
        {datasets.length === 0 && <p className="muted">No datasets loaded.</p>}
        {datasets.map((d) => (
          <div key={d.id} style={{ borderTop: '1px solid var(--border)', paddingTop: 12, marginTop: 12 }}>
            <div><strong>#{d.id}</strong> {d.original_filename}</div>
            <div className="muted">Rows: {d.row_count} (spam {d.spam_count}, legit {d.legit_count})</div>
            <button className="btn btn-primary" style={{ marginTop: 8 }} onClick={() => train(d.id)} disabled={loading}>
              Train from this dataset
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
