const NUMERIC = [
  'season',
  'mnth',
  'hr',
  'weekday',
  'weathersit',
  'year',
  'holiday',
  'workingday',
  'temp_c',
  'atemp_c',
  'humidity_pct',
  'windspeed',
];

export default function ScenarioForm({ title, options, form, onChange, onSubmit, submitLabel }) {
  const set = (key) => (e) => {
    const raw = e.target.value;
    onChange({ ...form, [key]: NUMERIC.includes(key) ? Number(raw) : raw });
  };

  const Wrapper = onSubmit ? 'form' : 'div';

  return (
    <Wrapper className="panel" onSubmit={onSubmit} style={{ display: 'grid', gap: '0.7rem' }}>
      {title && <h3>{title}</h3>}
      <div className="compare-grid">
        <div className="field">
          <label>Season</label>
          <select value={form.season} onChange={set('season')}>
            {(options?.seasons || []).map((s) => (
              <option key={s.value} value={s.value}>
                {s.label}
              </option>
            ))}
          </select>
        </div>
        <div className="field">
          <label>Weather</label>
          <select value={form.weathersit} onChange={set('weathersit')}>
            {(options?.weathers || []).map((s) => (
              <option key={s.value} value={s.value}>
                {s.label}
              </option>
            ))}
          </select>
        </div>
        <div className="field">
          <label>Month</label>
          <select value={form.mnth} onChange={set('mnth')}>
            {['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'].map((name, index) => (
              <option key={name} value={index + 1}>
                {name}
              </option>
            ))}
          </select>
        </div>
        <div className="field">
          <label>Hour</label>
          <select value={form.hr} onChange={set('hr')}>
            {Array.from({ length: 24 }, (_, hour) => (
              <option key={hour} value={hour}>
                {String(hour).padStart(2, '0')}:00
              </option>
            ))}
          </select>
        </div>
        <div className="field">
          <label>Weekday</label>
          <select value={form.weekday} onChange={set('weekday')}>
            {(options?.weekdays || []).map((s) => (
              <option key={s.value} value={s.value}>
                {s.label}
              </option>
            ))}
          </select>
        </div>
        <div className="field">
          <label>Year</label>
          <select value={form.year} onChange={set('year')}>
            <option value={2011}>2011</option>
            <option value={2012}>2012</option>
          </select>
        </div>
        <div className="field">
          <label>Working day</label>
          <select value={form.workingday} onChange={set('workingday')}>
            <option value={1}>Yes</option>
            <option value={0}>No</option>
          </select>
        </div>
        <div className="field">
          <label>Holiday</label>
          <select value={form.holiday} onChange={set('holiday')}>
            <option value={0}>No</option>
            <option value={1}>Yes</option>
          </select>
        </div>
        <div className="field">
          <label>Temp °C</label>
          <input type="number" step="0.1" value={form.temp_c} onChange={set('temp_c')} />
        </div>
        <div className="field">
          <label>Feels like °C</label>
          <input type="number" step="0.1" value={form.atemp_c} onChange={set('atemp_c')} />
        </div>
        <div className="field">
          <label>Humidity %</label>
          <input type="number" value={form.humidity_pct} onChange={set('humidity_pct')} />
        </div>
        <div className="field">
          <label>Wind speed (scaled)</label>
          <input type="number" step="0.1" value={form.windspeed} onChange={set('windspeed')} />
        </div>
      </div>
      {onSubmit && (
        <button className="btn btn-primary" type="submit" disabled={Boolean(submitLabel && submitLabel.includes('Estimating'))}>
          {submitLabel || 'Estimate rentals'}
        </button>
      )}
    </Wrapper>
  );
}

export const DEFAULT_SCENARIO = {
  season: 3,
  mnth: 7,
  hr: 17,
  weekday: 2,
  weathersit: 1,
  year: 2012,
  holiday: 0,
  workingday: 1,
  temp_c: 26,
  atemp_c: 28,
  humidity_pct: 55,
  windspeed: 12,
};
