import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import Layout from './components/Layout';
import About from './pages/About';
import Assistant from './pages/Assistant';
import Explore from './pages/Explore';
import Insights from './pages/Insights';
import Overview from './pages/Overview';
import Predict from './pages/Predict';
import Scenario from './pages/Scenario';

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Overview />} />
          <Route path="explore" element={<Explore />} />
          <Route path="insights" element={<Insights />} />
          <Route path="predict" element={<Predict />} />
          <Route path="scenario" element={<Scenario />} />
          <Route path="assistant" element={<Assistant />} />
          <Route path="about" element={<About />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
