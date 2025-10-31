import React, { useState } from 'react';
import TitleBar from './components/TitleBar';
import Dashboard from './components/Dashboard';
import BotControls from './components/BotControls';
import Settings from './components/Settings';
import CleanBackground from './components/CleanBackground';
import logo from './assets/img/logotext.png';
import './styles/main.scss';

function App() {
  const [activeTab, setActiveTab] = useState('dashboard');

  return (
    <>
      <CleanBackground />
      <TitleBar />
      <div className="app">
        {/* Sidebar Navigation */}
        <div className="sidebar">
          <div className="logo">
            <img src={logo} alt="StarTrade Logo" className="logo-img" />
          </div>

        <nav className="nav">
          <button
            className={`nav-item ${activeTab === 'dashboard' ? 'active' : ''}`}
            onClick={() => setActiveTab('dashboard')}
          >
            <span className="icon">📊</span>
            Dashboard
          </button>

          <button
            className={`nav-item ${activeTab === 'bot' ? 'active' : ''}`}
            onClick={() => setActiveTab('bot')}
          >
            <span className="icon">🤖</span>
            Bot Control
          </button>

          <button
            className={`nav-item ${activeTab === 'settings' ? 'active' : ''}`}
            onClick={() => setActiveTab('settings')}
          >
            <span className="icon">⚙️</span>
            Settings
          </button>
        </nav>

        <div className="sidebar-footer">
          <div className="version-badge">v1.0.0</div>
          <div className="mode-badge demo">DEMO</div>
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

export default App;

