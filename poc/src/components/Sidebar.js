import React, { useState } from 'react';
import './Sidebar.css';

function Sidebar({ onNewChat, onClearChats, onSelectChat, activeChatId, chatsList }) {
  const [isCollapsed, setIsCollapsed] = useState(false);

  const handleNewChat = () => {
    if (onNewChat) onNewChat();
  };

  const handleClearChats = () => {
    if (window.confirm("Are you sure you want to clear all chats? This cannot be undone.")) {
      if (onClearChats) onClearChats();
    }
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString();
  };

  return (
    <div className={`sidebar ${isCollapsed ? 'collapsed' : ''}`}>
      <div className={isCollapsed ? 'sidebar-header collapsed' : 'sidebar-header'}>
        {!isCollapsed && (
          <button className="new-chat-button" onClick={handleNewChat}>
            <span className="plus-icon">+</span> New Chat
          </button>
        )}
        <button 
          className="collapse-button" 
          onClick={() => setIsCollapsed(!isCollapsed)}
        >
          {isCollapsed ? '›' : '‹'}
        </button>
      </div>
      
      <div className="sidebar-content">
        <div className="sidebar-actions">
          <h3 className="recent-chats-header">Recent Chats</h3>
          {chatsList && chatsList.length > 0 && !isCollapsed && (
            <button className="clear-chats-button" onClick={handleClearChats}>
              Clear
            </button>
          )}
        </div>
        <div className="chat-list">
          {chatsList && chatsList.length > 0 ? (
            chatsList.map(chat => (
              <div
                key={chat.id}
                className={`chat-item ${chat.id === activeChatId ? 'active' : ''}`}
                onClick={() => onSelectChat(chat.id)}
              >
                <div className="chat-preview">
                  {chat.preview}
                </div>
                <div className="chat-date">
                  {formatDate(chat.lastUpdated)}
                </div>
              </div>
            ))
          ) : (
            <div className="no-chats-message">
              No recent chats
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default Sidebar;