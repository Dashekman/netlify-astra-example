import React, { useState, useEffect, useContext, createContext } from "react";
import "./App.css";
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Auth Context
const AuthContext = createContext();

const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [sessionToken, setSessionToken] = useState(localStorage.getItem('session_token'));
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (sessionToken) {
      fetchUserInfo();
    } else {
      setLoading(false);
    }
  }, [sessionToken]);

  const fetchUserInfo = async () => {
    try {
      const response = await axios.get(`${API}/auth/me`, {
        headers: { 'X-Session-ID': sessionToken }
      });
      setUser(response.data);
    } catch (error) {
      console.error('Failed to fetch user info:', error);
      logout();
    } finally {
      setLoading(false);
    }
  };

  const login = () => {
    const redirectUrl = encodeURIComponent(window.location.origin + '/profile');
    window.location.href = `https://auth.emergentagent.com/?redirect=${redirectUrl}`;
  };

  const logout = () => {
    setUser(null);
    setSessionToken(null);
    localStorage.removeItem('session_token');
  };

  const value = {
    user,
    sessionToken,
    loading,
    login,
    logout,
    setSessionToken,
    setUser
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

// Rich Text Editor Component
const RichTextEditor = ({ value, onChange, placeholder }) => {
  return (
    <div className="rich-text-editor">
      <div className="editor-toolbar">
        <button
          type="button"
          onClick={() => document.execCommand('bold')}
          className="toolbar-btn"
        >
          <strong>B</strong>
        </button>
        <button
          type="button"
          onClick={() => document.execCommand('italic')}
          className="toolbar-btn"
        >
          <em>I</em>
        </button>
        <button
          type="button"
          onClick={() => document.execCommand('underline')}
          className="toolbar-btn"
        >
          <u>U</u>
        </button>
      </div>
      <div
        contentEditable
        className="editor-content"
        placeholder={placeholder}
        onInput={(e) => onChange(e.target.innerHTML)}
        dangerouslySetInnerHTML={{ __html: value }}
      />
    </div>
  );
};

// Idea Form Component
const IdeaForm = ({ idea, onSave, onCancel }) => {
  const [formData, setFormData] = useState({
    title: idea?.title || '',
    description: idea?.description || '',
    category: idea?.category || '',
    tags: idea?.tags?.join(', ') || '',
    priority: idea?.priority || 'medium'
  });

  const handleSubmit = (e) => {
    e.preventDefault();
    const ideaData = {
      ...formData,
      tags: formData.tags.split(',').map(tag => tag.trim()).filter(tag => tag)
    };
    onSave(ideaData);
  };

  return (
    <div className="idea-form-overlay">
      <div className="idea-form">
        <h2>{idea ? 'Edit Idea' : 'New Idea'}</h2>
        <form onSubmit={handleSubmit}>
          <input
            type="text"
            placeholder="Idea title..."
            value={formData.title}
            onChange={(e) => setFormData({...formData, title: e.target.value})}
            className="form-input title-input"
            required
          />
          
          <RichTextEditor
            value={formData.description}
            onChange={(value) => setFormData({...formData, description: value})}
            placeholder="Describe your idea..."
          />
          
          <div className="form-row">
            <input
              type="text"
              placeholder="Category"
              value={formData.category}
              onChange={(e) => setFormData({...formData, category: e.target.value})}
              className="form-input"
            />
            
            <select
              value={formData.priority}
              onChange={(e) => setFormData({...formData, priority: e.target.value})}
              className="form-select"
            >
              <option value="low">Low Priority</option>
              <option value="medium">Medium Priority</option>
              <option value="high">High Priority</option>
              <option value="urgent">Urgent</option>
            </select>
          </div>
          
          <input
            type="text"
            placeholder="Tags (comma separated)"
            value={formData.tags}
            onChange={(e) => setFormData({...formData, tags: e.target.value})}
            className="form-input"
          />
          
          <div className="form-actions">
            <button type="button" onClick={onCancel} className="btn-secondary">
              Cancel
            </button>
            <button type="submit" className="btn-primary">
              Save Idea
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

// Idea Card Component
const IdeaCard = ({ idea, onEdit, onDelete, onStatusChange }) => {
  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'low': return 'bg-gray-100 text-gray-700';
      case 'medium': return 'bg-blue-100 text-blue-700';
      case 'high': return 'bg-orange-100 text-orange-700';
      case 'urgent': return 'bg-red-100 text-red-700';
      default: return 'bg-gray-100 text-gray-700';
    }
  };

  return (
    <div className={`idea-card ${idea.status === 'archived' ? 'archived' : ''}`}>
      <div className="idea-header">
        <h3 className="idea-title">{idea.title}</h3>
        <div className="idea-actions">
          <select
            value={idea.status}
            onChange={(e) => onStatusChange(idea.id, e.target.value)}
            className="status-select"
          >
            <option value="active">Active</option>
            <option value="completed">Completed</option>
            <option value="archived">Archived</option>
          </select>
          <button onClick={() => onEdit(idea)} className="btn-edit">✏️</button>
          <button onClick={() => onDelete(idea.id)} className="btn-delete">🗑️</button>
        </div>
      </div>
      
      <div 
        className="idea-description"
        dangerouslySetInnerHTML={{ __html: idea.description }}
      />
      
      <div className="idea-meta">
        <div className="idea-tags">
          {idea.category && (
            <span className="tag category-tag">{idea.category}</span>
          )}
          {idea.tags.map((tag, index) => (
            <span key={index} className="tag">{tag}</span>
          ))}
        </div>
        
        <div className="idea-info">
          <span className={`priority-badge ${getPriorityColor(idea.priority)}`}>
            {idea.priority}
          </span>
          <span className="idea-date">
            {new Date(idea.created_at).toLocaleDateString()}
          </span>
        </div>
      </div>
    </div>
  );
};

// Main Ideas Component
const Ideas = () => {
  const { sessionToken } = useAuth();
  const [ideas, setIdeas] = useState([]);
  const [filteredIdeas, setFilteredIdeas] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingIdea, setEditingIdea] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterStatus, setFilterStatus] = useState('all');
  const [filterPriority, setFilterPriority] = useState('all');
  const [categories, setCategories] = useState([]);

  useEffect(() => {
    fetchIdeas();
    fetchCategories();
  }, []);

  useEffect(() => {
    filterIdeas();
  }, [ideas, searchTerm, filterStatus, filterPriority]);

  const fetchIdeas = async () => {
    try {
      const response = await axios.get(`${API}/ideas`, {
        headers: { 'X-Session-ID': sessionToken }
      });
      setIdeas(response.data);
    } catch (error) {
      console.error('Failed to fetch ideas:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchCategories = async () => {
    try {
      const response = await axios.get(`${API}/categories`, {
        headers: { 'X-Session-ID': sessionToken }
      });
      setCategories(response.data);
    } catch (error) {
      console.error('Failed to fetch categories:', error);
    }
  };

  const filterIdeas = () => {
    let filtered = ideas;

    if (searchTerm) {
      filtered = filtered.filter(idea =>
        idea.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
        idea.description.toLowerCase().includes(searchTerm.toLowerCase()) ||
        idea.tags.some(tag => tag.toLowerCase().includes(searchTerm.toLowerCase()))
      );
    }

    if (filterStatus !== 'all') {
      filtered = filtered.filter(idea => idea.status === filterStatus);
    }

    if (filterPriority !== 'all') {
      filtered = filtered.filter(idea => idea.priority === filterPriority);
    }

    setFilteredIdeas(filtered);
  };

  const saveIdea = async (ideaData) => {
    try {
      if (editingIdea) {
        await axios.put(`${API}/ideas/${editingIdea.id}`, ideaData, {
          headers: { 'X-Session-ID': sessionToken }
        });
      } else {
        await axios.post(`${API}/ideas`, ideaData, {
          headers: { 'X-Session-ID': sessionToken }
        });
      }
      
      fetchIdeas();
      setShowForm(false);
      setEditingIdea(null);
    } catch (error) {
      console.error('Failed to save idea:', error);
    }
  };

  const deleteIdea = async (ideaId) => {
    if (window.confirm('Are you sure you want to delete this idea?')) {
      try {
        await axios.delete(`${API}/ideas/${ideaId}`, {
          headers: { 'X-Session-ID': sessionToken }
        });
        fetchIdeas();
      } catch (error) {
        console.error('Failed to delete idea:', error);
      }
    }
  };

  const changeStatus = async (ideaId, status) => {
    try {
      await axios.put(`${API}/ideas/${ideaId}`, { status }, {
        headers: { 'X-Session-ID': sessionToken }
      });
      fetchIdeas();
    } catch (error) {
      console.error('Failed to update status:', error);
    }
  };

  if (loading) {
    return <div className="loading">Loading your ideas...</div>;
  }

  return (
    <div className="ideas-container">
      <header className="ideas-header">
        <h1>💡 Idea Logger</h1>
        <button
          onClick={() => setShowForm(true)}
          className="btn-primary"
        >
          + New Idea
        </button>
      </header>

      <div className="ideas-filters">
        <input
          type="text"
          placeholder="Search ideas..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          className="search-input"
        />
        
        <select
          value={filterStatus}
          onChange={(e) => setFilterStatus(e.target.value)}
          className="filter-select"
        >
          <option value="all">All Status</option>
          <option value="active">Active</option>
          <option value="completed">Completed</option>
          <option value="archived">Archived</option>
        </select>
        
        <select
          value={filterPriority}
          onChange={(e) => setFilterPriority(e.target.value)}
          className="filter-select"
        >
          <option value="all">All Priorities</option>
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
          <option value="urgent">Urgent</option>
        </select>
      </div>

      <div className="ideas-grid">
        {filteredIdeas.length === 0 ? (
          <div className="empty-state">
            <h3>No ideas found</h3>
            <p>Start by creating your first idea!</p>
          </div>
        ) : (
          filteredIdeas.map(idea => (
            <IdeaCard
              key={idea.id}
              idea={idea}
              onEdit={(idea) => {
                setEditingIdea(idea);
                setShowForm(true);
              }}
              onDelete={deleteIdea}
              onStatusChange={changeStatus}
            />
          ))
        )}
      </div>

      {showForm && (
        <IdeaForm
          idea={editingIdea}
          onSave={saveIdea}
          onCancel={() => {
            setShowForm(false);
            setEditingIdea(null);
          }}
        />
      )}
    </div>
  );
};

// Profile Component (handles auth callback)
const Profile = () => {
  const { setSessionToken, setUser } = useAuth();

  useEffect(() => {
    const hash = window.location.hash;
    if (hash.includes('session_id=')) {
      const sessionId = hash.split('session_id=')[1];
      
      const createProfile = async () => {
        try {
          const response = await axios.post(`${API}/auth/profile`, {
            session_id: sessionId
          });
          
          localStorage.setItem('session_token', response.data.session_token);
          setSessionToken(response.data.session_token);
          setUser(response.data.user);
          
          // Redirect to home
          window.location.href = '/';
        } catch (error) {
          console.error('Failed to create profile:', error);
          window.location.href = '/';
        }
      };
      
      createProfile();
    }
  }, [setSessionToken, setUser]);

  return <div className="loading">Processing authentication...</div>;
};

// Login Component
const Login = () => {
  const { login } = useAuth();

  return (
    <div className="login-container">
      <div className="login-card">
        <h1>💡 Idea Logger</h1>
        <p>Capture, organize, and manage your brilliant ideas</p>
        <button onClick={login} className="login-btn">
          Sign In to Get Started
        </button>
      </div>
    </div>
  );
};

// Main App Component
function App() {
  const { user, loading } = useAuth();

  if (loading) {
    return <div className="loading">Loading...</div>;
  }

  // Handle auth callback
  if (window.location.pathname === '/profile') {
    return <Profile />;
  }

  return (
    <div className="App">
      {user ? <Ideas /> : <Login />}
    </div>
  );
}

// App with Auth Provider
const AppWithAuth = () => (
  <AuthProvider>
    <App />
  </AuthProvider>
);

export default AppWithAuth;