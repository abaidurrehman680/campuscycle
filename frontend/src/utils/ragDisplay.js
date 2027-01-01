const SOURCE_TITLES = {
  uci_bike_sharing: 'UCI Bike Sharing Dataset',
  kaggle_competition: 'Kaggle Bike Sharing Demand',
  capital_bikeshare_system_data: 'Capital Bikeshare System Data',
  capital_bikeshare_weather_safety: 'Capital Bikeshare Rental Agreement',
  nacto_station_siting: 'NACTO Bike Share Station Siting Guide',
  itdp_bikeshare_planning: 'ITDP Bikeshare Planning Guide',
  dataset_dictionary: 'CampusCycle data dictionary',
  demand_drivers: 'What drives bicycle-sharing demand',
  urban_mobility: 'Urban mobility notes',
  business_insights: 'CampusCycle business insights',
  model_notes: 'CampusCycle modeling notes',
  sources: 'CampusCycle source list',
  'CampusCycle analytics API': 'CampusCycle analytics API',
};

export function sourceTitle(title) {
  if (!title) return 'Source';
  return SOURCE_TITLES[title] || title.replaceAll('_', ' ');
}

export function cleanSnippet(snippet) {
  if (!snippet) return '';
  return String(snippet)
    .replace(/\|/g, ' ')
    .replace(/[#*_`]/g, '')
    .replace(/\s+/g, ' ')
    .trim()
    .slice(0, 180);
}
