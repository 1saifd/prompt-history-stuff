import React, { useState, useRef, useEffect } from 'react';
import { useAnalysis } from './hooks/useAnalysis';
import AnalysisForm from './features/analysis/AnalysisForm';
import AnalysisResults from './features/analysis/AnalysisResults';
import BusinessSteps from './features/steps/BusinessSteps';
import UseCaseDiagrams from './features/diagrams/UseCaseDiagrams';
import DevelopmentWorkflow from './features/workflow/DevelopmentWorkflow';
import QuestionsTab from './features/questions/questions';
import TabPanel from './components/TabPanel';
import Sidebar from './components/Sidebar'; // Import the new Sidebar component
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
  const [isAuthenticated, setIsAuthenticated] = useState(true);
  const [authView, setAuthView] = useState('signin');
  const [activeChatId, setActiveChatId] = useState(() => {
    // Generate a new unique ID for the current session
    return `chat-${Date.now()}-${Math.random().toString(36).substring(2, 9)}`;
  });
  const [isSidebarCollapsed, setIsSidebarCollapsed] = useState(false);
  const [savedChats, setSavedChats] = useState([]);
  
  const {
    input,
    setInput,
    response,
    analysis,
    loading,
    error,
    handleSubmit,
    loadSavedAnalysis
  } = useAnalysis();
  const [concept, setConcept] = useState('');

  // Load saved chats from localStorage when the component mounts
  useEffect(() => {
    const storedChats = localStorage.getItem('savedChats');
    if (storedChats) {
      setSavedChats(JSON.parse(storedChats));
    }
  }, []);

  useEffect(() => {
    setConcept(input);
  }, [input]);

  // Function to handle starting a new chat
  const handleNewChat = () => {
    // Generate a new unique ID
    const newChatId = `chat-${Date.now()}-${Math.random().toString(36).substring(2, 9)}`;
    setActiveChatId(newChatId);
    
    // Clear the current input and analysis
    setInput('');
    setActiveTab(0); // Reset to the Analysis tab
  };

  const handleClearChats = () => {
    localStorage.removeItem('savedChats');
  
    savedChats.forEach(chat => {
      localStorage.removeItem(`chat_content_${chat.id}`);
    });
    
    setSavedChats([]);
    
    const newChatId = `chat-${Date.now()}-${Math.random().toString(36).substring(2, 9)}`;
    setActiveChatId(newChatId);
    setInput('');
  };

  // Function to handle selecting a saved chat
  const handleSelectChat = async (chatId) => {
    setActiveChatId(chatId);
    
    // Load the chat data
    try {
      const savedChats = JSON.parse(localStorage.getItem('savedChats') || '[]');
      const selectedChat = savedChats.find(chat => chat.id === chatId);
      
      if (selectedChat) {
        // Now load the actual content for this chat
        const chatContent = localStorage.getItem(`chat_content_${chatId}`);
        
        if (chatContent) {
          const { input: savedInput, analysis: savedAnalysis } = JSON.parse(chatContent);
          setInput(savedInput || '');
          if (savedAnalysis) {
            await loadSavedAnalysis(savedAnalysis);
          }
        }
      }
    } catch (error) {
      console.error('Error loading chat:', error);
    }
  };

  // Save the current chat content whenever input or analysis changes
  useEffect(() => {
    if (activeChatId && input) {
      const chatContent = {
        input,
        analysis
      };
      
      localStorage.setItem(`chat_content_${activeChatId}`, JSON.stringify(chatContent));
      
      // Update the chats list
      const updatedChats = [...savedChats];
      const preview = input.slice(0, 40) + (input.length > 40 ? '...' : '');
      const timestamp = new Date().toISOString();
      
      const existingChatIndex = updatedChats.findIndex(chat => chat.id === activeChatId);
      
      if (existingChatIndex >= 0) {
        updatedChats[existingChatIndex] = {
          ...updatedChats[existingChatIndex],
          preview,
          lastUpdated: timestamp
        };
      } else {
        updatedChats.unshift({
          id: activeChatId,
          preview,
          created: timestamp,
          lastUpdated: timestamp
        });
      }
      
      // Sort by last updated
      updatedChats.sort((a, b) => new Date(b.lastUpdated) - new Date(a.lastUpdated));
      
      // Update both localStorage and state
      localStorage.setItem('savedChats', JSON.stringify(updatedChats));
      setSavedChats(updatedChats);
    }
  }, [input, analysis, activeChatId, savedChats]);

  // Modified handleSubmit to capture the active chat ID
  const wrappedHandleSubmit = (e) => {
    // If it's empty input, just generate a new chat ID 
    if (!input.trim()) {
      const newChatId = `chat-${Date.now()}-${Math.random().toString(36).substring(2, 9)}`;
      setActiveChatId(newChatId);
    }
    
    // Call the original handleSubmit
    handleSubmit(e);
  };

  return (
    <>
      {/* Render Sidebar */}
      <Sidebar
        onNewChat={handleNewChat}
        onSelectChat={handleSelectChat}
        onClearChats={handleClearChats}
        activeChatId={activeChatId}
        chatsList={savedChats}
      />
      
      {/* Main Content */}
      <div className={`main-content ${isSidebarCollapsed ? 'sidebar-collapsed' : ''}`}>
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
              onSubmit={wrappedHandleSubmit}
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

      {/* Add mobile sidebar toggle button */}
      <button 
        className="sidebar-toggle"
        onClick={() => setIsSidebarCollapsed(!isSidebarCollapsed)}
        aria-label="Toggle sidebar"
      >
        ☰
      </button>
    </>
  );
}

export default App;