import { useEffect, useState } from 'react';
import { api } from '../api/client';

const empty = {
  season: 'all',
  weather: 'all',
  workingday: 'all',
  holiday: 'all',
  year: 'all',
  hour: 'all',
  date_from: '',
  date_to: '',
};

export function useFilterState() {
  const [options, setOptions] = useState({ seasons: [], weathers: [], years: [], hours: [] });
  const [filters, setFilters] = useState(empty);
  const [bootError, setBootError] = useState('');

  useEffect(() => {
    api.filters().then(setOptions).catch((e) => setBootError(e.message));
  }, []);

  const params = {
    season: filters.season,
    weather: filters.weather,
    workingday: filters.workingday,
    holiday: filters.holiday,
    year: filters.year === 'all' ? undefined : Number(filters.year),
    hour: filters.hour === 'all' ? undefined : Number(filters.hour),
    date_from: filters.date_from || undefined,
    date_to: filters.date_to || undefined,
  };

  return { options, filters, setFilters, params, bootError };
}
