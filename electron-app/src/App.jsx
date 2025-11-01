import React, { useState } from 'react';
import { AuthProvider, useAuth } from './context/AuthContext';
import { DataProvider } from './context/DataContext';
import TitleBar from './components/TitleBar';
import Dashboard from './components/Dashboard';
import BotControls from './components/BotControls';
import Settings from './components/Settings';
import Login from './components/Login';
import Register from './components/Register';
import LicenseActivation from './components/LicenseActivation';
import CleanBackground from './components/CleanBackground';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faChartLine, faRobot, faGear, faSignOutAlt } from '@fortawesome/free-solid-svg-icons';
import logoText from './assets/img/logotext.png';
import './styles/main.scss';

function AppContent() {
  const { isAuthenticated, hasValidLicense, loading, logout, user } = useAuth();
  const [activeTab, setActiveTab] = useState('dashboard');
  const [authView, setAuthView] = useState('login'); // 'login' or 'register'

  // Show loading state
  if (loading) {
    return (
      <>
        <CleanBackground />
        <div className="loading-container">
          <div className="loading-spinner"></div>
          <p>Loading...</p>
        </div>
      </>
    );
  }

  // Not authenticated - show login/register
  if (!isAuthenticated) {
    return (
      <>
        <CleanBackground />
        <TitleBar />
        {authView === 'login' ? (
          <Login onSwitchToRegister={() => setAuthView('register')} />
        ) : (
          <Register onSwitchToLogin={() => setAuthView('login')} />
        )}
      </>
    );
  }

  // Authenticated but no valid license - show activation screen
  if (!hasValidLicense()) {
    return (
      <>
        <CleanBackground />
        <TitleBar />
        <LicenseActivation />
      </>
    );
  }

  // Fully authenticated with valid license - show main app
  return (
    <>
      <CleanBackground />
      <TitleBar />
      <div className="app">
        {/* Sidebar Navigation */}
        <div className="sidebar">
          <div className="logo">
            <img src={logoText} alt="StarTrade" className="logo-img" />
          </div>

          <nav className="nav">
            <button
              className={`nav-item ${activeTab === 'dashboard' ? 'active' : ''}`}
              onClick={() => setActiveTab('dashboard')}
            >
              <FontAwesomeIcon icon={faChartLine} className="icon" />
              Dashboard
            </button>

            <button
              className={`nav-item ${activeTab === 'bot' ? 'active' : ''}`}
              onClick={() => setActiveTab('bot')}
            >
              <FontAwesomeIcon icon={faRobot} className="icon" />
              Bot Control
            </button>

            <button
              className={`nav-item ${activeTab === 'settings' ? 'active' : ''}`}
              onClick={() => setActiveTab('settings')}
            >
              <FontAwesomeIcon icon={faGear} className="icon" />
              Settings
            </button>
          </nav>

          <div className="sidebar-footer">
            <div className="user-info">
              <span className="username">{user?.username}</span>
            </div>
            <button className="logout-btn" onClick={logout} title="Sign Out">
              <FontAwesomeIcon icon={faSignOutAlt} />
            </button>
            <div className="version-badge">v1.0.0</div>
          </div>
        </div>

        {/* Main Content */}
        <div className="main-content">
          {activeTab === 'dashboard' && <Dashboard />}
          {activeTab === 'bot' && <BotControls />}
          {activeTab === 'settings' && <Settings />}
        </div>
      </div>
    </>
  );
}

function App() {
  return (
    <AuthProvider>
      <DataProvider>
        <AppContent />
      </DataProvider>
    </AuthProvider>
  );
}

export default App;

