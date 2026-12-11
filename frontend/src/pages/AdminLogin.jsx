import { useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../services/apiClient';

export default function AdminLogin() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [msg, setMsg] = useState('');
  const [err, setErr] = useState('');
  const token = localStorage.getItem('sg_admin_token');

  const submit = async (e) => {
    e.preventDefault();
    setMsg(''); setErr('');
    try {
      const res = await api.post('/api/auth/token/', { username, password });
      const newToken = res.data?.token;
      if (newToken) {
        localStorage.setItem('sg_admin_token', newToken);
        setMsg('Token saved. Admin actions are now enabled for this browser session.');
        setPassword('');
      } else {
        setErr('No token returned from server.');
      }
    } catch (e) {
      const status = e?.response?.status;
      if (status === 400 || status === 401) {
        setErr('Invalid username or password.');
      } else {
        setErr(e?.response?.data?.detail || 'Login failed. Check backend is running.');
      }
    }
  };

  const logout = () => {
    localStorage.removeItem('sg_admin_token');
    setMsg('Logged out. Admin token cleared from this browser.');
    setErr('');
  };

  return (
    <div>
      <h1 style={{ marginTop: 0 }}>Admin Login</h1>
      <div className="card" style={{ maxWidth: 520 }}>
        <p className="muted">
          Status: {token ? <strong style={{ color: 'var(--success)' }}>Logged in (token set)</strong> : <strong>Not logged in</strong>}
        </p>
        {token && <p className="muted" style={{ wordBreak: 'break-all' }}>Token (masked): {token.slice(0, 8)}…</p>}
        <form onSubmit={submit}>
          <div style={{ marginBottom: 12 }}>
            <label className="muted">Username</label>
            <input className="input" value={username} onChange={(e) => setUsername(e.target.value)} autoComplete="username" />
          </div>
          <div style={{ marginBottom: 12 }}>
            <label className="muted">Password</label>
            <input className="input" type="password" value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="current-password" />
          </div>
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            <button className="btn btn-primary" type="submit">Log in</button>
            <button className="btn btn-secondary" type="button" onClick={logout}>Log out</button>
          </div>
        </form>
        {msg && <p className="success-text" style={{ marginTop: 12 }}>{msg}</p>}
        {err && <p className="error-text" style={{ marginTop: 12 }}>{err}</p>}
        <p className="muted" style={{ marginTop: 12 }}>
          After login, use <Link to="/datasets">Datasets</Link> to upload/train and <Link to="/history">Message History</Link> to clear records (admin only).
        </p>
      </div>
    </div>
  );
}
