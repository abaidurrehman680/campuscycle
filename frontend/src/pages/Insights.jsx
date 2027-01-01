import { useEffect, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { api } from '../api/client';
import Filters from '../components/Filters';
import StatusBanner from '../components/StatusBanner';
import { useFilterState } from '../hooks/useFilters';
import { monthLabel } from '../utils/chartLabels';

function heatColor(v, max) {
  const t = max ? v / max : 0;
  const r = Math.round(29 + t * (245 - 29));
  const g = Math.round(78 + t * (197 - 78));
  const b = Math.round(216 - t * 180);
  return `rgb(${r},${g},${b})`;
}

export default function Insights() {
  const { options, filters, setFilters, params, bootError } = useFilterState();
  const [weekday, setWeekday] = useState([]);
  const [weather, setWeather] = useState([]);
  const [monthly, setMonthly] = useState([]);
  const [working, setWorking] = useState([]);
  const [holiday, setHoliday] = useState([]);
  const [points, setPoints] = useState([]);
  const [heat, setHeat] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let alive = true;
    setLoading(true);
    Promise.all([
      api.chart('weekday', params),
      api.chart('weather', params),
      api.chart('monthly', params),
      api.chart('workingday', params),
      api.chart('holiday', params),
      api.chart('temp_demand', params),
      api.chart('heatmap', params),
    ])
      .then(([w, we, m, wd, hol, t, h]) => {
        if (!alive) return;
        setWeekday((w.labels || []).map((name, i) => ({ name, rentals: w.values[i] })));
        setWeather((we.labels || []).map((name, i) => ({ name, rentals: we.values[i] })));
        setMonthly((m.labels || []).map((month, i) => ({ month: monthLabel(month), rentals: m.values[i] })));
        setWorking((wd.labels || []).map((name, i) => ({ name, rentals: wd.values[i] })));
        setHoliday((hol.labels || []).map((name, i) => ({ name, rentals: hol.values[i] })));
        setPoints(t.points || []);
        setHeat(h);
        setError('');
      })
      .catch((e) => alive && setError(e.message))
      .finally(() => alive && setLoading(false));
    return () => {
      alive = false;
    };
  }, [filters]);

  const maxHeat = heat?.matrix ? Math.max(...heat.matrix.flat(), 1) : 1;
  const empty = !loading && !error && weekday.length === 0 && working.length === 0;

  return (
    <div className="page">
      <div className="section-head">
        <div>
          <h1>Insights and analytics</h1>
          <p>Interactive views of weekday, weather, holiday, month, temperature, and hour-by-day demand.</p>
        </div>
      </div>
      <Filters options={options} value={filters} onChange={setFilters} />
      <StatusBanner loading={loading} error={error || bootError} empty={empty} />
      <div className="chart-grid">
        <div className="panel chart-box">
          <h3>Weekday averages</h3>
          <p className="muted">Weekdays often show commute demand; weekends shift later in the day.</p>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={weekday}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" interval={0} tick={{ fontSize: 11 }} />
              <YAxis />
              <Tooltip />
              <Bar dataKey="rentals" fill="#1d4ed8" radius={[8, 8, 0, 0]} isAnimationActive={false} />
            </BarChart>
          </ResponsiveContainer>
        </div>
        <div className="panel chart-box">
          <h3>Weather impact</h3>
          <p className="muted">Clear hours usually outsell rain or snow hours.</p>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={weather}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" interval={0} tick={{ fontSize: 11 }} />
              <YAxis />
              <Tooltip />
              <Bar dataKey="rentals" fill="#0f766e" radius={[8, 8, 0, 0]} isAnimationActive={false} />
            </BarChart>
          </ResponsiveContainer>
        </div>
        <div className="panel chart-box">
          <h3>Working day vs weekend / holiday</h3>
          <p className="muted">Compare commute days with non-working days using the same filters.</p>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={working}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Bar dataKey="rentals" fill="#ca8a04" radius={[8, 8, 0, 0]} isAnimationActive={false} />
            </BarChart>
          </ResponsiveContainer>
        </div>
        <div className="panel chart-box">
          <h3>Holiday vs non-holiday</h3>
          <p className="muted">Holiday averages often look closer to leisure patterns than commute peaks.</p>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={holiday}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Bar dataKey="rentals" fill="#1d4ed8" radius={[8, 8, 0, 0]} isAnimationActive={false} />
            </BarChart>
          </ResponsiveContainer>
        </div>
        <div className="panel chart-box">
          <h3>Monthly trend</h3>
          <p className="muted">Warmer months typically lift average hourly demand.</p>
          <ResponsiveContainer width="100%" height={250}>
            <LineChart data={monthly}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="month" interval={0} tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Line type="monotone" dataKey="rentals" stroke="#ca8a04" strokeWidth={2} isAnimationActive={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
        <div className="panel chart-box">
          <h3>Temperature vs rentals</h3>
          <p className="muted">Higher temperatures usually associate with more rentals.</p>
          <ResponsiveContainer width="100%" height={250}>
            <ScatterChart>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="temp_c" name="Temp °C" tick={{ fontSize: 11 }} />
              <YAxis dataKey="cnt" name="Rentals" tick={{ fontSize: 11 }} />
              <Tooltip />
              <Scatter data={points} fill="#1d4ed8" fillOpacity={0.45} isAnimationActive={false} />
            </ScatterChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="panel" style={{ marginTop: '1rem' }}>
        <h3>Demand heatmap (weekday × hour)</h3>
        <p className="muted">The most useful rebalancing view: busy commute cells versus quiet overnight cells.</p>
        {heat?.matrix ? (
          <div className="heatmap">
            <div className="heat-row">
              <div />
              {heat.hours.map((h) => (
                <div className="heat-label" key={h}>
                  {h}
                </div>
              ))}
            </div>
            {heat.matrix.map((row, i) => (
              <div className="heat-row" key={heat.days[i]}>
                <div className="heat-label">{heat.days[i]}</div>
                {row.map((v, j) => (
                  <div
                    key={`${i}-${j}`}
                    className="heat-cell"
                    title={`${heat.days[i]} ${j}:00 — ${v}`}
                    style={{ background: heatColor(v, maxHeat) }}
                  />
                ))}
              </div>
            ))}
          </div>
        ) : (
          !loading && <p className="muted">No heatmap values for the current filters.</p>
        )}
      </div>
    </div>
  );
}
