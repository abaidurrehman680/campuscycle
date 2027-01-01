export default function StatusBanner({ loading, error, empty, waking, loadingLabel }) {
  if (waking) {
    return (
      <div className="banner status-card">
        <span className="status-dot" />
        Connecting to the live API. Please wait a moment.
      </div>
    );
  }
  if (loading) {
    return (
      <div className="banner status-card">
        <span className="status-dot" />
        {loadingLabel || 'Loading live data…'}
      </div>
    );
  }
  if (error) return <div className="banner error-banner">{error}</div>;
  if (empty) {
    return (
      <div className="empty-state">
        <strong>No matching records</strong>
        <p>Adjust the filters or search terms to see results from the dataset.</p>
      </div>
    );
  }
  return null;
}
