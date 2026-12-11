export default function Settings() {
  return (
    <div>
      <h1 style={{ marginTop: 0 }}>Settings</h1>
      <div className="card" style={{ maxWidth: 720 }}>
        <h3 style={{ marginTop: 0 }}>Privacy</h3>
        <p className="muted">
          Predictions are stored in the database (message text, label, probabilities, model version, timestamp) to power history and dashboard analytics.
          Use <strong>Message History</strong> to delete records or clear all (admin). Admin actions require a token from <strong>Admin Login</strong>.
        </p>
        <p className="muted">
          This is a demo/portfolio app. Do not submit sensitive personal data you would not want stored.
        </p>
      </div>
    </div>
  );
}
