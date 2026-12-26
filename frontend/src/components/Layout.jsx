import { useEffect, useState } from 'react';
import { NavLink, Outlet } from 'react-router-dom';
import { api } from '../api/client';

const links = [
  ['/', 'Overview'],
  ['/explore', 'Explore'],
  ['/insights', 'Insights'],
  ['/predict', 'Predictions'],
  ['/scenario', 'Scenario'],
  ['/assistant', 'Assistant'],
  ['/about', 'About'],
];

export default function Layout() {
  const [theme, setTheme] = useState(() => localStorage.getItem('cc-theme') || 'dark');
  const [waking, setWaking] = useState(false);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem('cc-theme', theme);
  }, [theme]);

  useEffect(() => {
    const t = setTimeout(() => setWaking(true), 2500);
    api
      .health()
      .then(() => setWaking(false))
      .catch(() => setWaking(true))
      .finally(() => clearTimeout(t));
  }, []);

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <NavLink to="/" className="brand">
          <span className="brand-mark">CampusCycle</span>
          <span className="brand-sub">Bike Demand</span>
        </NavLink>
        <nav className="side-links">
          {links.map(([to, label]) => (
            <NavLink key={to} to={to} end={to === '/'}>
              {label}
            </NavLink>
          ))}
        </nav>
        <button className="btn btn-ghost" type="button" onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}>
          {theme === 'dark' ? 'Light mode' : 'Dark mode'}
        </button>
      </aside>
      <div className="main-col">
        <div className="mobile-nav">
          {links.map(([to, label]) => (
            <NavLink key={to} to={to} end={to === '/'}>
              {label}
            </NavLink>
          ))}
          <button className="btn btn-ghost mobile-theme" type="button" onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}>
            {theme === 'dark' ? 'Light mode' : 'Dark mode'}
          </button>
        </div>
        {waking && (
          <div className="banner wake">Server is waking up. Please wait a moment and refresh if needed.</div>
        )}
        <Outlet />
      </div>
    </div>
  );
}
