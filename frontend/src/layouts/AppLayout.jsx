import { NavLink, Outlet } from 'react-router-dom';

export default function AppLayout() {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <h2>SpamGuard AI</h2>
        <NavLink to="/" className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`} end>Dashboard</NavLink>
        <NavLink to="/detect" className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}>Spam Detection</NavLink>
        <NavLink to="/analytics" className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}>Analytics</NavLink>
        <NavLink to="/history" className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}>Message History</NavLink>
        <NavLink to="/model" className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}>Model Performance</NavLink>
        <NavLink to="/datasets" className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}>Datasets</NavLink>
        <NavLink to="/admin/login" className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}>Admin Login</NavLink>
        <NavLink to="/settings" className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}>Settings</NavLink>
      </aside>
      <main className="main-area">
        <Outlet />
      </main>
    </div>
  );
}
