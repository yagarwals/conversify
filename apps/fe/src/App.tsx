import React, { useState } from "react";
import "./index.css";

type RegisteredApi = {
  id: string;
  name: string;
  description: string;
  method: string;
  url_template: string;
  path_params: string[];
  query_params: string[];
  body_schema?: Record<string, any>;
};

type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: Date;
};

type SeedPrompt = {
  id: string;
  title: string;
  content: string;
};

export function App() {
  const [showRegisterModal, setShowRegisterModal] = useState(false);
  const [registeredApis, setRegisteredApis] = useState<RegisteredApi[]>([]);
  const [seedPrompts, setSeedPrompts] = useState<SeedPrompt[]>([]);
  const [selectedPromptId, setSelectedPromptId] = useState<string>("default");
  const [showPromptModal, setShowPromptModal] = useState(false);
  const [expandedPromptId, setExpandedPromptId] = useState<string | null>(null);
  const [selectedApi, setSelectedApi] = useState<RegisteredApi | null>(null);
  const [expandedApiId, setExpandedApiId] = useState<string | null>(null);
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([]);
  const [messageInput, setMessageInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [leftPanelWidth, setLeftPanelWidth] = useState(50); // percentage
  const [leftPanelSplit, setLeftPanelSplit] = useState(70); // percentage height of top section
  const [isDragging, setIsDragging] = useState(false);
  const [isVerticalDragging, setIsVerticalDragging] = useState(false);

  // Load registered APIs on mount
  React.useEffect(() => {
    const fetchRegisteredApis = async () => {
      try {
        const response = await fetch("http://localhost:8000/api/mcp/registered");
        if (response.ok) {
          const data = await response.json();
          const apis = data.apis.map((api: Omit<RegisteredApi, "id">, index: number) => ({
            ...api,
            id: `${api.name}-${index}`,
          }));
          setRegisteredApis(apis);
        }
      } catch (error) {
        console.error("Failed to fetch registered APIs:", error);
      }
    };

    const fetchSeedPrompts = async () => {
      try {
        const response = await fetch("http://localhost:8000/api/agent/prompts");
        if (response.ok) {
          const data = await response.json();
          setSeedPrompts(data.prompts);
        }
      } catch (error) {
        console.error("Failed to fetch seed prompts:", error);
      }
    };

    fetchRegisteredApis();
    fetchSeedPrompts();
  }, []);

  const handleRegisterPrompt = async (title: string, content: string) => {
    setLoading(true);
    try {
      const response = await fetch("http://localhost:8000/api/agent/prompts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title, content }),
      });
      
      const result = await response.json();
      if (result.status === "success") {
        setSeedPrompts([...seedPrompts, result.prompt]);
        setShowPromptModal(false);
        alert(`Prompt "${title}" registered successfully!`);
      } else {
        alert(`Error: ${result.detail || "Failed to register prompt"}`);
      }
    } catch (error) {
      console.error("Prompt registration error:", error);
      alert("Failed to connect to backend.");
    } finally {
      setLoading(false);
    }
  };

  const handleRegisterApi = async (api: Omit<RegisteredApi, "id">) => {
    setLoading(true);
    try {
      const response = await fetch("http://localhost:8000/api/mcp/register", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          name: api.name,
          description: api.description,
          method: api.method,
          url_template: api.url_template,
          path_params: api.path_params,
          query_params: api.query_params,
          body_schema: api.body_schema,
        }),
      });

      const result = await response.json();

      if (result.status === "registered") {
        const newApi: RegisteredApi = {
          ...api,
          id: Date.now().toString(),
        };
        setRegisteredApis([...registeredApis, newApi]);
        setShowRegisterModal(false);
        alert(`API "${api.name}" registered successfully!`);
      } else {
        alert(`Error: ${result.message || "Failed to register API"}`);
      }
    } catch (error) {
      console.error("Registration error:", error);
      alert("Failed to connect to backend. Please ensure the server is running.");
    } finally {
      setLoading(false);
    }
  };

  const handleSendMessage = async () => {
    if (!messageInput.trim()) return;

    const newMessage: ChatMessage = {
      id: Date.now().toString(),
      role: "user",
      content: messageInput,
      timestamp: new Date(),
    };

    setChatMessages([...chatMessages, newMessage]);
    setMessageInput("");
    setLoading(true);

    try {
      const selectedPrompt = seedPrompts.find(p => p.id === selectedPromptId);
      const response = await fetch("http://localhost:8000/api/agent/ask", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ 
          question: messageInput,
          system_prompt: selectedPrompt?.content 
        }),
      });

      const data = await response.json();

      const assistantMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: data.answer || "Sorry, I encountered an error.",
        timestamp: new Date(),
      };
      setChatMessages((prev) => [...prev, assistantMessage]);
    } catch (error) {
      console.error("Failed to send message:", error);
      const errorMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: "Sorry, I could not connect to the server.",
        timestamp: new Date(),
      };
      setChatMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleMouseDown = (e: React.MouseEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleVerticalMouseDown = (e: React.MouseEvent) => {
    e.preventDefault();
    setIsVerticalDragging(true);
  };

  const handleMouseMove = (e: MouseEvent) => {
    if (isDragging) {
      const container = document.querySelector('.main-content');
      if (!container) return;

      const containerRect = container.getBoundingClientRect();
      const newWidth = ((e.clientX - containerRect.left) / containerRect.width) * 100;

      // Constrain between 20% and 80%
      if (newWidth >= 20 && newWidth <= 80) {
        setLeftPanelWidth(newWidth);
      }
    } else if (isVerticalDragging) {
      const container = document.querySelector('.left-panel');
      if (!container) return;

      const containerRect = container.getBoundingClientRect();
      const newHeight = ((e.clientY - containerRect.top) / containerRect.height) * 100;

      // Constrain between 20% and 80%
      if (newHeight >= 20 && newHeight <= 80) {
        setLeftPanelSplit(newHeight);
      }
    }
  };

  const handleMouseUp = () => {
    setIsDragging(false);
    setIsVerticalDragging(false);
  };

  React.useEffect(() => {
    if (isDragging || isVerticalDragging) {
      document.addEventListener('mousemove', handleMouseMove);
      document.addEventListener('mouseup', handleMouseUp);
      return () => {
        document.removeEventListener('mousemove', handleMouseMove);
        document.removeEventListener('mouseup', handleMouseUp);
      };
    }
  }, [isDragging, isVerticalDragging]);

  return (
    <div className="app-container">
      {/* Header */}
      <header className="header">
        <h1 className="app-title">Conversify</h1>
      </header>

      {/* Main Content */}
      <div className="main-content">
        {/* Left Panel - API List */}
        <div className="left-panel" style={{ width: `${leftPanelWidth}%` }}>
          <div className="panel-section" style={{ height: `${leftPanelSplit}%`, borderBottom: 'none', overflowY: 'hidden', display: 'flex', flexDirection: 'column' }}>
            <div className="panel-header">
              <h2 className="panel-title">Registered APIs</h2>
              <button className="register-btn" onClick={() => setShowRegisterModal(true)}>
                + Register
              </button>
            </div>
            <div className="api-list" style={{ overflowY: 'auto' }}>
              {registeredApis.length === 0 ? (
                <div className="empty-state">
                  <p>No APIs registered yet.</p>
                  <p className="empty-hint">Click "Register" to add your first API</p>
                </div>
              ) : (
                registeredApis.map((api) => (
                  <div
                    key={api.id}
                    className={`api-card ${selectedApi?.id === api.id ? "selected" : ""} ${
                      expandedApiId === api.id ? "expanded" : ""
                    }`}
                  >
                    <div
                      className="api-card-header"
                      onClick={() => {
                        setSelectedApi(api);
                        setExpandedApiId(expandedApiId === api.id ? null : api.id);
                      }}
                    >
                      <div className="api-header-left">
                        <span className="api-name">{api.name}</span>
                        <span className={`api-method ${api.method.toLowerCase()}`}>
                          {api.method}
                        </span>
                      </div>
                      <span className="expand-icon">
                        {expandedApiId === api.id ? "−" : "+"}
                      </span>
                    </div>

                    {api.description && (
                      <div className="api-description">{api.description}</div>
                    )}

                    <div className="api-details">
                      <div className="api-detail-row">
                        <span className="detail-label">URL:</span>
                        <span className="detail-value">{api.url_template}</span>
                      </div>
                      {api.path_params.length > 0 && (
                        <div className="api-detail-row">
                          <span className="detail-label">Path Params:</span>
                          <span className="detail-value">{api.path_params.join(", ")}</span>
                        </div>
                      )}
                      {api.query_params.length > 0 && (
                        <div className="api-detail-row">
                          <span className="detail-label">Query Params:</span>
                          <span className="detail-value">{api.query_params.join(", ")}</span>
                        </div>
                      )}
                    </div>

                    {expandedApiId === api.id && (
                      <div className="api-expanded-details">
                        {api.path_params.length > 0 && (
                          <div className="detail-section">
                            <div className="detail-label">Path Parameters:</div>
                            <div className="params-list">
                              {api.path_params.map((param) => (
                                <span key={param} className="param-badge">
                                  {param}
                                </span>
                              ))}
                            </div>
                          </div>
                        )}

                        {api.query_params.length > 0 && (
                          <div className="detail-section">
                            <div className="detail-label">Query Parameters:</div>
                            <div className="params-list">
                              {api.query_params.map((param) => (
                                <span key={param} className="param-badge">
                                  {param}
                                </span>
                              ))}
                            </div>
                          </div>
                        )}

                        {api.body_schema && Object.keys(api.body_schema).length > 0 && (
                          <div className="detail-section">
                            <div className="detail-label">Body Schema:</div>
                            <pre className="detail-pre">
                              {JSON.stringify(api.body_schema, null, 2)}
                            </pre>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                ))
              )}
            </div>
          </div>
          
          {/* Vertical Resizable Divider */}
          <div 
            className={`resize-handle-vertical ${isVerticalDragging ? 'dragging' : ''}`}
            onMouseDown={handleVerticalMouseDown}
          >
            <div className="resize-handle-bar-vertical"></div>
          </div>
          
          <div className="panel-section" style={{ height: `${100 - leftPanelSplit}%`, display: 'flex', flexDirection: 'column' }}>
            <div className="panel-header">
              <h2 className="panel-title">Context</h2>
              <button className="register-btn" onClick={() => setShowPromptModal(true)}>
                + Add
              </button>
            </div>
            <div className="api-list" style={{ overflowY: 'auto' }}>
              {seedPrompts.map(prompt => (
                <div 
                  key={prompt.id} 
                  className={`api-card ${expandedPromptId === prompt.id ? "expanded" : ""}`}
                  onClick={() => setExpandedPromptId(expandedPromptId === prompt.id ? null : prompt.id)}
                >
                  <div className="api-card-header" style={{ marginBottom: expandedPromptId === prompt.id ? '0.75rem' : '0' }}>
                    <div className="api-name">{prompt.title}</div>
                    <span className="expand-icon">
                      {expandedPromptId === prompt.id ? "−" : "+"}
                    </span>
                  </div>
                  
                  {expandedPromptId === prompt.id && (
                    <div className="api-description" style={{ fontSize: '0.9rem', whiteSpace: 'pre-wrap', marginTop: '0.5rem' }}>
                      {prompt.content}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Resizable Divider */}
        <div 
          className={`resize-handle ${isDragging ? 'dragging' : ''}`}
          onMouseDown={handleMouseDown}
        >
          <div className="resize-handle-bar"></div>
        </div>

        {/* Right Panel - Chat Only */}
        <div className="right-panel" style={{ width: `${100 - leftPanelWidth}%` }}>
          <div className="chat-section">
            <div className="chat-header">
              <h3>API Chat</h3>
            </div>
            <div className="chat-messages">
              {chatMessages.length === 0 ? (
                <div className="empty-state">
                  <p>No messages yet. Start a conversation!</p>
                </div>
              ) : (
                chatMessages.map((message) => (
                  <div key={message.id} className={`message ${message.role}`}>
                    <div className="message-header">
                      <span className="message-role">
                        {message.role === "user" ? "You" : "Assistant"}
                      </span>
                      <span className="message-time">
                        {message.timestamp.toLocaleTimeString()}
                      </span>
                    </div>
                    <div className="message-content">{message.content}</div>
                  </div>
                ))
              )}
            </div>
            <div className="chat-input-container">
              <div className="input-actions-bar">
                <select 
                  className="prompt-selector"
                  value={selectedPromptId}
                  onChange={(e) => setSelectedPromptId(e.target.value)}
                  title="Select System Prompt"
                >
                  <option value="">No System Prompt</option>
                  {seedPrompts.map(prompt => (
                    <option key={prompt.id} value={prompt.id}>
                      {prompt.title}
                    </option>
                  ))}
                </select>
              </div>
              <div className="input-wrapper">
                <input
                  type="text"
                  className="chat-input"
                  placeholder="Type your message..."
                  value={messageInput}
                  onChange={(e) => setMessageInput(e.target.value)}
                  onKeyPress={(e) => e.key === "Enter" && handleSendMessage()}
                />
                <button className="send-btn" onClick={handleSendMessage}>
                  Send
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Register Modal */}
      {showRegisterModal && (
        <RegisterModal
          onClose={() => setShowRegisterModal(false)}
          onRegister={handleRegisterApi}
          loading={loading}
        />
      )}

      {/* Prompt Modal */}
      {showPromptModal && (
        <PromptModal
          onClose={() => setShowPromptModal(false)}
          onRegister={handleRegisterPrompt}
          loading={loading}
        />
      )}
    </div>
  );
}

// Prompt Modal Component
function PromptModal({
  onClose,
  onRegister,
  loading,
}: {
  onClose: () => void;
  onRegister: (title: string, content: string) => void;
  loading: boolean;
}) {
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onRegister(title, content);
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Add Seed Prompt</h2>
          <button className="close-btn" onClick={onClose}>
            ×
          </button>
        </div>
        <form onSubmit={handleSubmit} className="register-form">
          <div className="form-group">
            <label>Title *</label>
            <input
              type="text"
              required
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="e.g., Code Reviewer"
            />
          </div>

          <div className="form-group">
            <label>Content *</label>
            <textarea
              required
              value={content}
              onChange={(e) => setContent(e.target.value)}
              placeholder="Enter the system prompt instructions..."
              rows={10}
            />
          </div>

          <div className="modal-actions">
            <button type="button" className="cancel-btn" onClick={onClose} disabled={loading}>
              Cancel
            </button>
            <button type="submit" className="submit-btn" disabled={loading}>
              {loading ? "Adding..." : "Add Prompt"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

// Register Modal Component
function RegisterModal({
  onClose,
  onRegister,
  loading,
}: {
  onClose: () => void;
  onRegister: (api: Omit<RegisteredApi, "id">) => void;
  loading: boolean;
}) {
  const [formData, setFormData] = useState({
    name: "",
    description: "",
    url_template: "",
    method: "GET",
    path_params: "",
    query_params: "",
    body_schema: "",
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    try {
      const api: Omit<RegisteredApi, "id"> = {
        name: formData.name,
        description: formData.description,
        method: formData.method,
        url_template: formData.url_template,
        path_params: formData.path_params
          ? formData.path_params.split(",").map((p) => p.trim()).filter(Boolean)
          : [],
        query_params: formData.query_params
          ? formData.query_params.split(",").map((p) => p.trim()).filter(Boolean)
          : [],
        body_schema: formData.body_schema ? JSON.parse(formData.body_schema) : undefined,
      };

      onRegister(api);
    } catch (error) {
      alert("Invalid JSON format in body schema");
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Register New API</h2>
          <button className="close-btn" onClick={onClose}>
            ×
          </button>
        </div>
        <form onSubmit={handleSubmit} className="register-form">
          <div className="form-group">
            <label>API Name *</label>
            <input
              type="text"
              required
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              placeholder="e.g., get_weather_data"
            />
            <span className="form-hint">Must be a valid identifier (no spaces)</span>
          </div>

          <div className="form-group">
            <label>Description *</label>
            <textarea
              required
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              placeholder="Brief description of what this API does"
              rows={2}
            />
          </div>

          <div className="form-group">
            <label>URL Template *</label>
            <input
              type="text"
              required
              value={formData.url_template}
              onChange={(e) => setFormData({ ...formData, url_template: e.target.value })}
              placeholder="e.g., https://api.example.com/users/{user_id}"
            />
            <span className="form-hint">Use {"{param}"} for path parameters</span>
          </div>

          <div className="form-group">
            <label>Method *</label>
            <select
              value={formData.method}
              onChange={(e) => setFormData({ ...formData, method: e.target.value })}
            >
              <option value="GET">GET</option>
              <option value="POST">POST</option>
              <option value="PUT">PUT</option>
              <option value="DELETE">DELETE</option>
              <option value="PATCH">PATCH</option>
            </select>
          </div>

          <div className="form-group">
            <label>Path Parameters</label>
            <input
              type="text"
              value={formData.path_params}
              onChange={(e) => setFormData({ ...formData, path_params: e.target.value })}
              placeholder="e.g., user_id, post_id"
            />
            <span className="form-hint">Comma-separated list of path parameter names</span>
          </div>

          <div className="form-group">
            <label>Query Parameters</label>
            <input
              type="text"
              value={formData.query_params}
              onChange={(e) => setFormData({ ...formData, query_params: e.target.value })}
              placeholder="e.g., limit, offset, sort"
            />
            <span className="form-hint">Comma-separated list of query parameter names</span>
          </div>

          <div className="form-group">
            <label>Body Schema (JSON)</label>
            <textarea
              value={formData.body_schema}
              onChange={(e) => setFormData({ ...formData, body_schema: e.target.value })}
              placeholder='{"type": "object", "properties": {...}}'
              rows={4}
            />
            <span className="form-hint">JSON schema for request body (optional)</span>
          </div>

          <div className="modal-actions">
            <button type="button" className="cancel-btn" onClick={onClose} disabled={loading}>
              Cancel
            </button>
            <button type="submit" className="submit-btn" disabled={loading}>
              {loading ? "Registering..." : "Register API"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}


