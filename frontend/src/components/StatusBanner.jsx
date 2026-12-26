export default function StatusBanner({ loading, error, empty, waking }) {
  if (waking) {
    return <div className="banner">Server is waking up. First request on a free host can take up to a minute.</div>;
  }
  if (loading) return <div className="banner">Loading live data from the API…</div>;
  if (error) return <div className="banner error-banner">{error}</div>;
  if (empty) return <div className="banner">No records match the current filters.</div>;
  return null;
}
