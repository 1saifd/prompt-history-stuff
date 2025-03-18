import React, { useState, useRef, useEffect } from 'react';
import { useAnalysis } from './hooks/useAnalysis';
import AnalysisForm from './features/analysis/AnalysisForm';
import AnalysisResults from './features/analysis/AnalysisResults';
import BusinessSteps from './features/steps/BusinessSteps';
import UseCaseDiagrams from './features/diagrams/UseCaseDiagrams';
import DevelopmentWorkflow from './features/workflow/DevelopmentWorkflow';
import QuestionsTab from './features/questions/questions';
import TabPanel from './components/TabPanel';
import SignIn from './features/SignIn';
import SignUp from './features/SignUp';
import './styles/layout.css';
import './styles/forms.css';
import './styles/analysis.css';
import './styles/tabs.css';
import './App.css';
import './styles/auth.css';

function ProfileButton({ isAuthenticated, setIsAuthenticated }) {
  const [isDropdownOpen, setIsDropdownOpen] = useState(false);
  const dropdownRef = useRef(null);
  
  // Close dropdown when clicking outside
  useEffect(() => {
    function handleClickOutside(event) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setIsDropdownOpen(false);
      }
    }
    
    document.addEventListener("mousedown", handleClickOutside);
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, []);

  const handleLogout = () => {
    // Implement logout functionality
    localStorage.removeItem('token');
    setIsAuthenticated(false);
    setIsDropdownOpen(false);
    console.log('User logged out');
  };

  return (
    <div className="profile-container" ref={dropdownRef}>
      <button 
        className="profile-button" 
        onClick={() => setIsDropdownOpen(!isDropdownOpen)}
        aria-label="User profile"
      >
        <div className="avatar">
          <span>👤</span>
        </div>
      </button>
      
      {isDropdownOpen && (
        <div className="profile-dropdown">
          <button onClick={handleLogout}>Logout</button>
        </div>
      )}
    </div>
  );
}

function App() {
  const [activeTab, setActiveTab] = useState(0);
  const [isAuthenticated, setIsAuthenticated] = useState(() => {
    return localStorage.getItem('token') ? true : false;
  });
  const [authView, setAuthView] = useState('signin'); // 'signin' or 'signup'
  
  const {
    input,
    setInput,
    response,
    analysis,
    loading,
    error,
    handleSubmit
  } = useAnalysis();
  const [concept, setConcept] = useState('');

  useEffect(() => {
    setConcept(input);
  }, [input]);

  if (!isAuthenticated) {
    return (
      <div className="app-container">
        <div className="auth-container">
          {authView === 'signin' ? (
            <SignIn setAuth={setIsAuthenticated} setView={setAuthView} />
          ) : (
            <SignUp setView={setAuthView} />
          )}
        </div>
      </div>
    );
  }

  return (
    <div className="main-content">
      <div className="container">
        <header className="header">
          <div className="header-content">
            <h1>Proof Of Concept Generator</h1>
            <p>Transform your ideas into comprehensive analysis with AI-powered insights</p>
            <div className="header-description">
              <p>Get detailed feedback on risks, use cases, recommendations, and stakeholder analysis</p>
            </div>
          </div>
          <ProfileButton isAuthenticated={isAuthenticated} setIsAuthenticated={setIsAuthenticated} />
        </header>

        <div className="content-layout">
          <AnalysisForm
            input={input}
            loading={loading}
            onInputChange={setInput}
            onSubmit={handleSubmit}
          />

          <div className="tabs" role="tablist">
            <div className="tab-buttons">
              <button
                role="tab"
                aria-selected={activeTab === 0}
                className={activeTab === 0 ? 'active' : ''}
                onClick={() => setActiveTab(0)}>
                Analysis
              </button>
              <button
                role="tab"
                aria-selected={activeTab === 1}
                className={activeTab === 1 ? 'active' : ''}
                onClick={() => setActiveTab(1)}>
                Business Steps
              </button>
              <button
                role="tab"
                aria-selected={activeTab === 2}
                className={activeTab === 2 ? 'active' : ''}
                onClick={() => setActiveTab(2)}>
                Use Cases
              </button>
              <button
                role="tab"
                aria-selected={activeTab === 3}
                className={activeTab === 3 ? 'active' : ''}
                onClick={() => setActiveTab(3)}>
                Development
              </button>
              <button
                role="tab"
                aria-selected={activeTab === 4}
                className={activeTab === 4 ? 'active' : ''}
                onClick={() => setActiveTab(4)}>
                Questions
              </button>
            </div>

            <TabPanel value={activeTab} index={0}>
              <AnalysisResults
                analysis={analysis}
                response={response}
                error={error}
                loading={loading}
              />
            </TabPanel>

            <TabPanel value={activeTab} index={1}>
              <BusinessSteps analysis={analysis} />
            </TabPanel>

            <TabPanel value={activeTab} index={2}>
              <UseCaseDiagrams analysis={analysis} />
            </TabPanel>

            <TabPanel value={activeTab} index={3}>
              <DevelopmentWorkflow analysis={analysis} />
            </TabPanel>

            <TabPanel value={activeTab} index={4}>
              <QuestionsTab concept={concept} />
            </TabPanel>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
