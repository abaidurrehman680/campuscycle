import { useEffect, useState } from 'react';
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { api } from '../api/client';
import ScenarioForm, { DEFAULT_SCENARIO } from '../components/ScenarioForm';
import StatusBanner from '../components/StatusBanner';
import { formatHoldoutTick } from '../utils/chartLabels';

export default function Predict() {
  const [options, setOptions] = useState(null);
  const [metrics, setMetrics] = useState(null);
  const [holdout, setHoldout] = useState([]);
  const [form, setForm] = useState(DEFAULT_SCENARIO);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [estimating, setEstimating] = useState(false);

  useEffect(() => {
    Promise.all([api.modelOptions(), api.modelMetrics(), api.holdout()])
      .then(([o, m, h]) => {
        setOptions(o);
        setMetrics(m);
        setHoldout(
          (h.items || []).map((r) => ({
            datetime: r.datetime,
            actual: r.cnt,
            predicted: r.predicted,
          })),
        );
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  const submit = async (e) => {
    e.preventDefault();
    setError('');
    setEstimating(true);
    try {
      setResult(await api.predict(form));
    } catch (err) {
      setError(err.message);
    } finally {
      setEstimating(false);
    }
  };

  const m = metrics?.metrics;

  return (
    <div className="page">
      <div className="section-head">
        <div>
          <h1>Predictions</h1>
          <p>
            Enter calendar and weather conditions to estimate hourly rentals with the required
            Linear Regression model. This is a historical model estimate, not a live forecast.
          </p>
        </div>
      </div>
      <StatusBanner loading={loading} error={error && !result ? error : ''} />

      <div className="chart-grid">
        <ScenarioForm
          options={options}
          form={form}
          onChange={setForm}
          onSubmit={submit}
          submitLabel={estimating ? 'Estimating…' : 'Estimate rentals'}
        />
        <div className="panel">
          <h3>Model evaluation</h3>
          {m ? (
            <ul className="insight-list">
              <li>Linear Regression MAE: {m.mae?.toFixed(2)} rentals/hour</li>
              <li>RMSE: {m.rmse?.toFixed(2)} rentals/hour</li>
              <li>R²: {m.r2?.toFixed(3)}</li>
              <li>
                Baseline (hour and working day): MAE {m.baseline?.mae?.toFixed(2)} rentals/hour
              </li>
              <li>
                Random Forest comparison MAE: {m.random_forest?.mae?.toFixed(2)} · R²{' '}
                {m.random_forest?.r2?.toFixed(3)}
              </li>
              <li>
                Log1p Linear Regression MAE: {m.linear_log1p?.mae?.toFixed(2)} · R²{' '}
                {m.linear_log1p?.r2?.toFixed(3)}
              </li>
              <li>Split: {m.split === 'chronological_80_20' ? 'Chronological 80/20' : m.split}</li>
              <li>{m.underfit_note}</li>
            </ul>
          ) : (
            <p className="muted">Loading model metrics…</p>
          )}
          {!result && !loading && (
            <div className="empty-state empty-state-panel">
              <strong>No estimate yet</strong>
              <p>Choose the calendar and weather fields, then estimate hourly rentals.</p>
            </div>
          )}
          {result && (
            <div style={{ marginTop: '1rem' }}>
              <div className="kpi">
                <div className="label">Predicted rentals</div>
                <div className="value">{result.predicted_rentals}</div>
                <div className="muted">{result.unit}</div>
              </div>
              <div className="alert" style={{ marginTop: '0.8rem' }}>
                Historical Linear Regression estimate. Casual and registered counts were excluded to prevent leakage.
              </div>
            </div>
          )}
          {error && result && <p className="error">{error}</p>}
        </div>
      </div>

      <div className="panel chart-box" style={{ marginTop: '1rem' }}>
        <h3>Holdout: actual vs predicted (last week of test window)</h3>
        {holdout.length === 0 ? (
          <p className="muted">No holdout sample is available yet.</p>
        ) : (
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={holdout}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="datetime" tickFormatter={formatHoldoutTick} minTickGap={28} tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="actual" stroke="#1d4ed8" dot={false} isAnimationActive={false} />
              <Line type="monotone" dataKey="predicted" stroke="#f5c518" dot={false} isAnimationActive={false} />
            </LineChart>
          </ResponsiveContainer>
        )}
      </div>
    </div>
  );
}
