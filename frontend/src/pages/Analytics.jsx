import { useEffect, useState } from 'react';
import { Bar, BarChart, CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import api from '../services/apiClient';

export default function Analytics() {
  const [data, setData] = useState(null);
  const [trends, setTrends] = useState([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [granularity, setGranularity] = useState('day');
  const [label, setLabel] = useState('');

  const buildParams = () => {
    const p = new URLSearchParams();
    if (startDate) p.set('start_date', startDate);
    if (endDate) p.set('end_date', endDate);
    p.set('granularity', granularity);
    if (label) p.set('label', label);
    return p.toString();
  };

  const load = () => {
    setLoading(true);
    setError('');
    const qs = buildParams();
    Promise.all([
      api.get('/api/dashboard/'),
      api.get(`/api/dashboard/trends/?${qs}`),
    ])
      .then(([dRes, tRes]) => {
        setData(dRes.data);
        setTrends(tRes.data.series || []);
      })
      .catch((err) => setError(err?.response?.data?.detail || 'Failed to load analytics'))
      .finally(() => setLoading(false));
  };

  useEffect(() => { load(); }, [granularity, label]);

  const applyFilters = (e) => {
    e.preventDefault();
    load();
  };

  const exportCsv = () => {
    const qs = buildParams();
    const base = api.defaults.baseURL || '';
    window.open(`${base}/api/dashboard/trends/export/?${qs}`, '_blank');
  };

  if (!data && loading) return <p>Loading analytics...</p>;

  const t = data?.totals || {};
  const chartData = [
    { name: 'Spam', count: t.spam_count || 0 },
    { name: 'Legitimate', count: t.legit_count || 0 },
  ];

  return (
    <div>
      <h1 style={{ marginTop: 0 }}>Analytics</h1>
      <div className="card" style={{ marginBottom: 16 }}>
        <h3 style={{ marginTop: 0 }}>Filters</h3>
        <form onSubmit={applyFilters} style={{ display: 'flex', flexWrap: 'wrap', gap: 12, alignItems: 'end' }}>
          <div>
            <label className="muted">Start date</label>
            <input className="input" type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} />
          </div>
          <div>
            <label className="muted">End date</label>
            <input className="input" type="date" value={endDate} onChange={(e) => setEndDate(e.target.value)} />
          </div>
          <div>
            <label className="muted">Granularity</label>
            <select className="input" value={granularity} onChange={(e) => setGranularity(e.target.value)}>
              <option value="day">Daily</option>
              <option value="week">Weekly</option>
              <option value="month">Monthly</option>
            </select>
          </div>
          <div>
            <label className="muted">Label</label>
            <select className="input" value={label} onChange={(e) => setLabel(e.target.value)}>
              <option value="">All</option>
              <option value="SPAM">SPAM</option>
              <option value="NOT_SPAM">NOT_SPAM</option>
            </select>
          </div>
          <button className="btn btn-secondary" type="submit">Apply</button>
          <button className="btn btn-secondary" type="button" onClick={exportCsv}>Export CSV</button>
        </form>
        {error && <p className="error-text" style={{ marginTop: 12 }}>{error}</p>}
      </div>
      <div className="card" style={{ marginBottom: 16 }}>
        <h3 style={{ marginTop: 0 }}>Spam vs Legitimate (all recorded predictions)</h3>
        {t.total_messages === 0 ? (
          <p className="muted">No predictions yet. Use Spam Detection to generate data.</p>
        ) : (
          <div style={{ width: '100%', height: 280 }}>
            <ResponsiveContainer>
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="count" fill="#2563EB" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>
      <div className="card" style={{ marginBottom: 16 }}>
        <h3 style={{ marginTop: 0 }}>Trend ({granularity})</h3>
        {loading ? <p>Loading...</p> : trends.length === 0 ? (
          <p className="muted">No data for the selected filters.</p>
        ) : (
          <div style={{ width: '100%', height: 280 }}>
            <ResponsiveContainer>
              <LineChart data={trends}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="period" />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Line type="monotone" dataKey="total" stroke="#06B6D4" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>
      <div className="card">
        <p className="muted">Total analyzed (all time, dashboard totals): {t.total_messages ?? 0} | Spam %: {t.spam_percentage ?? 0}%</p>
      </div>
    </div>
  );
}
