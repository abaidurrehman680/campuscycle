import { useEffect, useState } from 'react';
import { api } from '../api/client';
import ScenarioForm, { DEFAULT_SCENARIO } from '../components/ScenarioForm';
import StatusBanner from '../components/StatusBanner';

const SCENARIO_B = {
  ...DEFAULT_SCENARIO,
  weathersit: 3,
  temp_c: 12,
  atemp_c: 10,
  humidity_pct: 82,
  windspeed: 20,
  hr: 8,
};

export default function Scenario() {
  const [options, setOptions] = useState(null);
  const [formA, setFormA] = useState(DEFAULT_SCENARIO);
  const [formB, setFormB] = useState(SCENARIO_B);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [comparing, setComparing] = useState(false);

  useEffect(() => {
    api
      .modelOptions()
      .then(setOptions)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  const submit = async (e) => {
    e.preventDefault();
    setError('');
    setComparing(true);
    try {
      setResult(await api.compare(formA, formB));
    } catch (err) {
      setError(err.message);
    } finally {
      setComparing(false);
    }
  };

  return (
    <div className="page">
      <div className="section-head">
        <div>
          <h1>Scenario simulator</h1>
          <p>
            Compare two weather and time scenarios side by side. Both numbers are Linear
            Regression estimates, not a live operations forecast.
          </p>
        </div>
      </div>
      <StatusBanner loading={loading} error={!result ? error : ''} />
      <form onSubmit={submit}>
        <div className="compare-grid">
          <ScenarioForm title="Scenario A" options={options} form={formA} onChange={setFormA} />
          <ScenarioForm title="Scenario B" options={options} form={formB} onChange={setFormB} />
        </div>
        <button className="btn btn-primary" type="submit" disabled={comparing} style={{ marginTop: '1rem' }}>
          {comparing ? 'Comparing…' : 'Compare scenarios'}
        </button>
      </form>
      {error && result && <p className="error">{error}</p>}
      {!result && !loading && (
        <div className="empty-state" style={{ marginTop: '1rem' }}>
          <strong>No comparison yet</strong>
          <p>Set two scenarios and compare them to see estimated hourly rentals.</p>
        </div>
      )}
      {result && (
        <div className="result-grid" style={{ marginTop: '1rem' }}>
          <div className="panel">
            <h3>Scenario A estimate</h3>
            <div className="kpi">
              <div className="label">Predicted rentals</div>
              <div className="value">{result.scenario_a.predicted_rentals}</div>
              <div className="muted">{result.scenario_a.unit}</div>
            </div>
          </div>
          <div className="panel">
            <h3>Scenario B estimate</h3>
            <div className="kpi">
              <div className="label">Predicted rentals</div>
              <div className="value">{result.scenario_b.predicted_rentals}</div>
              <div className="muted">{result.scenario_b.unit}</div>
            </div>
          </div>
          <div className="panel">
            <h3>Difference (A − B)</h3>
            <div className="kpi">
              <div className="label">Rentals per hour</div>
              <div className="value">{result.difference}</div>
            </div>
            <div className="alert" style={{ marginTop: '0.8rem' }}>
              {result.note}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
