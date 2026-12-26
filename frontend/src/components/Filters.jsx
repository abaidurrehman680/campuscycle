export default function Filters({ options, value, onChange }) {
  const set = (key) => (e) => onChange({ ...value, [key]: e.target.value });
  return (
    <div className="filters panel">
      <div className="field">
        <label>Season</label>
        <select value={value.season || 'all'} onChange={set('season')}>
          <option value="all">All</option>
          {(options.seasons || []).map((s) => (
            <option key={s}>{s}</option>
          ))}
        </select>
      </div>
      <div className="field">
        <label>Weather</label>
        <select value={value.weather || 'all'} onChange={set('weather')}>
          <option value="all">All</option>
          {(options.weathers || []).map((s) => (
            <option key={s}>{s}</option>
          ))}
        </select>
      </div>
      <div className="field">
        <label>Day type</label>
        <select value={value.workingday || 'all'} onChange={set('workingday')}>
          <option value="all">All</option>
          <option value="1">Working day</option>
          <option value="0">Weekend / holiday</option>
        </select>
      </div>
      <div className="field">
        <label>Holiday</label>
        <select value={value.holiday || 'all'} onChange={set('holiday')}>
          <option value="all">All</option>
          <option value="1">Holiday</option>
          <option value="0">Non-holiday</option>
        </select>
      </div>
      <div className="field">
        <label>Year</label>
        <select value={value.year || 'all'} onChange={set('year')}>
          <option value="all">All</option>
          {(options.years || []).map((y) => (
            <option key={y} value={y}>
              {y}
            </option>
          ))}
        </select>
      </div>
      <div className="field">
        <label>Hour</label>
        <select value={value.hour ?? 'all'} onChange={set('hour')}>
          <option value="all">All</option>
          {(options.hours || []).map((h) => (
            <option key={h} value={h}>
              {String(h).padStart(2, '0')}:00
            </option>
          ))}
        </select>
      </div>
      <div className="field">
        <label>Date from</label>
        <input type="date" value={value.date_from || ''} min={options.date_min} max={options.date_max} onChange={set('date_from')} />
      </div>
      <div className="field">
        <label>Date to</label>
        <input type="date" value={value.date_to || ''} min={options.date_min} max={options.date_max} onChange={set('date_to')} />
      </div>
    </div>
  );
}
