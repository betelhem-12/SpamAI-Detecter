import { useEffect, useState } from 'react';
import api from '../services/apiClient';

export default function ModelPerformance() {
  const [data, setData] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get('/api/model/performance/')
      .then((res) => setData(res.data))
      .catch((err) => {
        const d = err?.response?.data;
        setError(d?.message || d?.detail || 'No model performance data available.');
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <p>Loading...</p>;
  if (error) return <p className="error-text">{error}</p>;
  if (!data || data.available === false) return <p className="muted">No model trained yet.</p>;

  const tm = data.test_metrics || {};
  return (
    <div>
      <h1 style={{ marginTop: 0 }}>Model Performance</h1>
      <div className="card" style={{ maxWidth: 900 }}>
        <p><strong>Algorithm:</strong> {data.algorithm_name}</p>
        <p><strong>Model version:</strong> {data.model_version}</p>
        <p><strong>Trained at:</strong> {data.trained_at || '—'}</p>
        <p><strong>Dataset:</strong> {data.dataset_source || '—'}</p>
        <p><strong>Train size:</strong> {data.train_size ?? '—'} | <strong>Test size:</strong> {data.test_size ?? '—'}</p>
        <hr />
        <h3>Test metrics (held-out test set)</h3>
        <p>Accuracy: {tm.accuracy != null ? (tm.accuracy * 100).toFixed(2) + '%' : '—'}</p>
        <p>Precision (SPAM): {tm.precision_spam != null ? (tm.precision_spam * 100).toFixed(2) + '%' : '—'}</p>
        <p>Recall (SPAM): {tm.recall_spam != null ? (tm.recall_spam * 100).toFixed(2) + '%' : '—'}</p>
        <p>F1 (SPAM): {tm.f1_spam != null ? (tm.f1_spam * 100).toFixed(2) + '%' : '—'}</p>
        <p>ROC-AUC (SPAM): {tm.roc_auc_spam != null ? Number(tm.roc_auc_spam).toFixed(4) : '—'}</p>
        <p><strong>Confusion matrix</strong> (rows true [NOT_SPAM, SPAM], cols pred [NOT_SPAM, SPAM]):</p>
        <pre style={{ background: '#f1f5f9', padding: 12, borderRadius: 8 }}>{JSON.stringify(tm.confusion_matrix, null, 2)}</pre>
      </div>
    </div>
  );
}
