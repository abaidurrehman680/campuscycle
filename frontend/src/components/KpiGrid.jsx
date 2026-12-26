export default function KpiGrid({ kpis }) {
  if (!kpis) return null;
  const coverage =
    kpis.date_from && kpis.date_to ? `${kpis.date_from} → ${kpis.date_to}` : '—';
  const items = [
    ['Total rentals', kpis.total_rentals?.toLocaleString()],
    ['Avg / hour', kpis.avg_hourly],
    ['Avg / day', Math.round(kpis.avg_daily || 0).toLocaleString()],
    ['Peak hour', kpis.peak_hour == null ? '—' : `${String(kpis.peak_hour).padStart(2, '0')}:00`],
    ['Records', kpis.records?.toLocaleString()],
    ['Date coverage', coverage],
  ];
  return (
    <div className="grid-kpi">
      {items.map(([label, value]) => (
        <div className="kpi" key={label}>
          <div className="label">{label}</div>
          <div className="value kpi-value-sm">{value}</div>
        </div>
      ))}
    </div>
  );
}
