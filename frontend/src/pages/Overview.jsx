import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { api } from '../api/client';
import Filters from '../components/Filters';
import KpiGrid from '../components/KpiGrid';
import StatusBanner from '../components/StatusBanner';
import { useFilterState } from '../hooks/useFilters';
import { HOUR_TICKS } from '../utils/chartLabels';

export default function Overview() {
  const { options, filters, setFilters, params, bootError } = useFilterState();
  const [kpis, setKpis] = useState(null);
  const [hourly, setHourly] = useState([]);
  const [season, setSeason] = useState([]);
  const [insights, setInsights] = useState([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let alive = true;
    setLoading(true);
    Promise.all([
      api.kpis(params),
      api.chart('hourly', params),
      api.chart('season', params),
      api.insights(params),
    ])
      .then(([k, h, s, ins]) => {
        if (!alive) return;
        setKpis(k);
        setHourly((h.labels || []).map((hour, i) => ({ hour, rentals: h.values[i] })));
        setSeason((s.labels || []).map((name, i) => ({ name, rentals: s.values[i] })));
        setInsights(ins.insights || []);
        setError('');
      })
      .catch((e) => alive && setError(e.message))
      .finally(() => alive && setLoading(false));
    return () => {
      alive = false;
    };
  }, [filters]);

  return (
    <div className="page">
      <section className="hero">
        <h1 className="hero-brand">
          Campus<span>Cycle</span>
        </h1>
        <p>
          Explore how hour, season, weather, holidays, and working days shape bike-share demand.
          Filter live KPIs, inspect patterns, and simulate rental scenarios with Linear Regression.
        </p>
        <div className="cta-row">
          <Link className="btn btn-primary" to="/insights">
            View insights
          </Link>
          <Link className="btn btn-ghost" to="/predict">
            Open predictions
          </Link>
        </div>
      </section>

      <div className="section-head">
        <div>
          <h2>Live demand snapshot</h2>
          <p>KPIs and charts are calculated by FastAPI from the cleaned hourly dataset.</p>
        </div>
      </div>
      <Filters options={options} value={filters} onChange={setFilters} />
      <StatusBanner
        loading={loading}
        error={error || bootError}
        empty={!loading && !error && kpis && kpis.records === 0}
      />
      <KpiGrid kpis={kpis} loading={loading} />

      <div className="chart-grid" style={{ marginTop: '1rem' }}>
        <div className="panel chart-box">
          <h3>Average rentals by hour</h3>
          <ResponsiveContainer width="100%" height={260}>
            <LineChart data={hourly}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="hour" ticks={HOUR_TICKS} interval={0} tick={{ fontSize: 10 }} />
              <YAxis tick={{ fontSize: 11 }} label={{ value: 'Rentals', angle: -90, position: 'insideLeft', style: { fontSize: 11 } }} />
              <Tooltip />
              <Line type="monotone" dataKey="rentals" stroke="#1d4ed8" dot={false} strokeWidth={2} isAnimationActive={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
        <div className="panel chart-box">
          <h3>Average rentals by season</h3>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={season}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} label={{ value: 'Rentals', angle: -90, position: 'insideLeft', style: { fontSize: 11 } }} />
              <Tooltip />
              <Bar dataKey="rentals" fill="#f5c518" radius={[8, 8, 0, 0]} isAnimationActive={false} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="panel" style={{ marginTop: '1rem' }}>
        <h3>Operational insights</h3>
        {insights.length === 0 && !loading ? (
          <p className="muted">No insights for the current filters.</p>
        ) : (
          <ul className="insight-list">
            {insights.map((t) => (
              <li key={t}>{t}</li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
