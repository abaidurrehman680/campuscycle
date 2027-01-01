import { useEffect, useState } from 'react';
import { api } from '../api/client';
import Filters from '../components/Filters';
import StatusBanner from '../components/StatusBanner';
import { useFilterState } from '../hooks/useFilters';

const DEFINITIONS = [
  ['cnt', 'Total hourly rentals. This is the modeling target.'],
  ['casual / registered', 'Shown for EDA only. They sum to cnt and are excluded from the model.'],
  ['season_name', 'Winter, Spring, Summer, Fall. Season 1 is Winter because January uses season 1.'],
  ['weather_name', 'Clear, Mist, Light rain/snow, Heavy rain/snow.'],
  ['workingday', '1 if the day is neither a weekend nor a holiday.'],
  ['holiday', '1 if the date is a holiday.'],
  ['temp_c / humidity_pct', 'Normalized weather fields converted to Celsius and percent.'],
];

export default function Explore() {
  const { options, filters, setFilters, params, bootError } = useFilterState();
  const [sortBy, setSortBy] = useState('datetime');
  const [sortDir, setSortDir] = useState('desc');
  const [page, setPage] = useState(1);
  const [query, setQuery] = useState('');
  const [data, setData] = useState({ items: [], total: 0 });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setPage(1);
  }, [filters, query]);

  useEffect(() => {
    let alive = true;
    setLoading(true);
    api
      .records({ ...params, q: query || undefined, sort_by: sortBy, sort_dir: sortDir, page, page_size: 20 })
      .then((res) => {
        if (!alive) return;
        setData(res);
        setError('');
      })
      .catch((e) => alive && setError(e.message))
      .finally(() => alive && setLoading(false));
    return () => {
      alive = false;
    };
  }, [filters, query, sortBy, sortDir, page]);

  const toggleSort = (col) => {
    if (sortBy === col) setSortDir((d) => (d === 'asc' ? 'desc' : 'asc'));
    else {
      setSortBy(col);
      setSortDir('desc');
    }
  };

  const pages = Math.max(1, Math.ceil((data.total || 0) / 20));
  const exportHref = api.exportUrl({ ...params, q: query || undefined });

  return (
    <div className="page">
      <div className="section-head">
        <div>
          <h1>Explore records</h1>
          <p>Filter, search, sort, and export hourly bike-share rows from the live API.</p>
        </div>
        <a className="btn btn-primary" href={exportHref}>
          Export CSV
        </a>
      </div>
      <Filters options={options} value={filters} onChange={setFilters} />
      <div className="panel" style={{ marginBottom: '1rem' }}>
        <div className="field">
          <label>Search</label>
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search season, weather, weekday, or datetime"
          />
        </div>
      </div>
      <StatusBanner loading={loading} error={error || bootError} empty={!loading && !error && data.total === 0} />
      <div className="panel">
        <div className="muted" style={{ marginBottom: '0.6rem' }}>
          {data.total?.toLocaleString()} records
        </div>
        <div className="table-wrap">
          <table className="data">
            <thead>
              <tr>
                {[
                  ['datetime', 'Datetime'],
                  ['season_name', 'Season'],
                  ['weather_name', 'Weather'],
                  ['temp_c', 'Temp °C'],
                  ['humidity_pct', 'Humidity %'],
                  ['holiday', 'Holiday'],
                  ['workingday', 'Working day'],
                  ['casual', 'Casual'],
                  ['registered', 'Registered'],
                  ['cnt', 'Total rentals'],
                ].map(([col, label]) => (
                  <th key={col} onClick={() => toggleSort(col)}>
                    {label}
                    {sortBy === col ? (sortDir === 'asc' ? ' ↑' : ' ↓') : ''}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {(data.items || []).map((r) => (
                <tr key={r.datetime}>
                  <td>{r.datetime}</td>
                  <td>{r.season_name}</td>
                  <td>{r.weather_name}</td>
                  <td>{r.temp_c}</td>
                  <td>{r.humidity_pct}</td>
                  <td>{r.holiday ? 'Yes' : 'No'}</td>
                  <td>{r.workingday ? 'Yes' : 'No'}</td>
                  <td>{r.casual}</td>
                  <td>{r.registered}</td>
                  <td>{r.cnt}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="pager">
          <button className="btn btn-ghost" disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>
            Previous
          </button>
          <span className="muted">
            Page {page} / {pages}
          </span>
          <button className="btn btn-ghost" disabled={page >= pages} onClick={() => setPage((p) => p + 1)}>
            Next
          </button>
        </div>
      </div>
      <div className="panel" style={{ marginTop: '1rem' }}>
        <h3>Data definitions</h3>
        <ul className="insight-list">
          {DEFINITIONS.map(([name, text]) => (
            <li key={name}>
              <strong>{name}:</strong> {text}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
