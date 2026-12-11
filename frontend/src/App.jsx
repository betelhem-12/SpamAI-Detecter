import { Route, Routes } from 'react-router-dom';
import AppLayout from './layouts/AppLayout';
import Dashboard from './pages/Dashboard';
import SpamDetection from './pages/SpamDetection';
import MessageHistory from './pages/MessageHistory';
import ModelPerformance from './pages/ModelPerformance';
import DatasetManagement from './pages/DatasetManagement';
import AdminLogin from './pages/AdminLogin';
import Settings from './pages/Settings';
import Analytics from './pages/Analytics';

export default function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route path="/" element={<Dashboard />} />
        <Route path="/detect" element={<SpamDetection />} />
        <Route path="/history" element={<MessageHistory />} />
        <Route path="/model" element={<ModelPerformance />} />
        <Route path="/datasets" element={<DatasetManagement />} />
        <Route path="/analytics" element={<Analytics />} />
        <Route path="/admin/login" element={<AdminLogin />} />
        <Route path="/settings" element={<Settings />} />
      </Route>
    </Routes>
  );
}
