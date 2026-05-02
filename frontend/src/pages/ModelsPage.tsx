import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api/client';

interface AIModel {
  id: number;
  name: string;
  version: string;
  model_type: string;
  framework: string;
  risk_level: string;
  status: string;
  intended_purpose: string;
  updated_at: string;
}

export default function ModelsPage() {
  const [models, setModels] = useState<AIModel[]>([]);
  const [loading, setLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);
  const [form, setForm] = useState({
    name: '', version: '1.0', description: '', model_type: '', framework: '',
    intended_purpose: '', training_data_description: '', accuracy_score: '',
  });
  const [creating, setCreating] = useState(false);
  const navigate = useNavigate();

  const fetchModels = () => {
    api.get('/models').then(res => setModels(res.data)).finally(() => setLoading(false));
  };

  useEffect(() => { fetchModels(); }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setCreating(true);
    try {
      await api.post('/models', {
        ...form,
        accuracy_score: form.accuracy_score ? parseFloat(form.accuracy_score) : null,
      });
      setShowCreate(false);
      setForm({ name: '', version: '1.0', description: '', model_type: '', framework: '', intended_purpose: '', training_data_description: '', accuracy_score: '' });
      fetchModels();
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to create model');
    } finally {
      setCreating(false);
    }
  };

  if (loading) return <div className="loading-page"><div className="loading-spinner" /><p>Loading models...</p></div>;

  return (
    <div className="fade-in">
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <h1 className="page-title">🤖 AI Model Registry</h1>
          <p className="page-subtitle">Register and manage your AI systems for EU AI Act compliance</p>
        </div>
        <button className="btn btn-primary" onClick={() => setShowCreate(true)}>+ Register Model</button>
      </div>

      <div className="page-body">
        {/* Create Modal */}
        {showCreate && (
          <div style={{
            position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
            background: 'rgba(0,0,0,0.7)', display: 'flex', alignItems: 'center',
            justifyContent: 'center', zIndex: 1000,
          }} onClick={() => setShowCreate(false)}>
            <div className="card fade-in" style={{ width: '100%', maxWidth: 560, maxHeight: '90vh', overflow: 'auto' }} onClick={e => e.stopPropagation()}>
              <h2 style={{ fontSize: 20, fontWeight: 700, marginBottom: 20 }}>Register New AI Model</h2>
              <form onSubmit={handleCreate}>
                <div className="form-group">
                  <label className="form-label">Model Name *</label>
                  <input className="form-input" value={form.name} onChange={e => setForm({...form, name: e.target.value})} placeholder="e.g. Fraud Detection v2" required />
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
                  <div className="form-group">
                    <label className="form-label">Version</label>
                    <input className="form-input" value={form.version} onChange={e => setForm({...form, version: e.target.value})} />
                  </div>
                  <div className="form-group">
                    <label className="form-label">Accuracy Score</label>
                    <input className="form-input" type="number" step="0.01" min="0" max="1" value={form.accuracy_score} onChange={e => setForm({...form, accuracy_score: e.target.value})} placeholder="0.95" />
                  </div>
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
                  <div className="form-group">
                    <label className="form-label">Model Type</label>
                    <select className="form-select" value={form.model_type} onChange={e => setForm({...form, model_type: e.target.value})}>
                      <option value="">Select type...</option>
                      <option value="classification">Classification</option>
                      <option value="regression">Regression</option>
                      <option value="nlp">NLP / Language</option>
                      <option value="computer_vision">Computer Vision</option>
                      <option value="recommendation">Recommendation</option>
                      <option value="generative">Generative AI</option>
                      <option value="other">Other</option>
                    </select>
                  </div>
                  <div className="form-group">
                    <label className="form-label">Framework</label>
                    <select className="form-select" value={form.framework} onChange={e => setForm({...form, framework: e.target.value})}>
                      <option value="">Select framework...</option>
                      <option value="scikit-learn">scikit-learn</option>
                      <option value="pytorch">PyTorch</option>
                      <option value="tensorflow">TensorFlow</option>
                      <option value="xgboost">XGBoost</option>
                      <option value="huggingface">HuggingFace</option>
                      <option value="openai">OpenAI API</option>
                      <option value="gemini">Google Gemini</option>
                      <option value="custom">Custom</option>
                    </select>
                  </div>
                </div>
                <div className="form-group">
                  <label className="form-label">Intended Purpose *</label>
                  <textarea className="form-textarea" value={form.intended_purpose} onChange={e => setForm({...form, intended_purpose: e.target.value})} placeholder="Describe the purpose of this AI system..." required />
                </div>
                <div className="form-group">
                  <label className="form-label">Training Data Description</label>
                  <textarea className="form-textarea" value={form.training_data_description} onChange={e => setForm({...form, training_data_description: e.target.value})} placeholder="Describe the training data sources..." style={{ minHeight: 80 }} />
                </div>
                <div className="form-group">
                  <label className="form-label">Description</label>
                  <textarea className="form-textarea" value={form.description} onChange={e => setForm({...form, description: e.target.value})} placeholder="Additional details about this model..." style={{ minHeight: 80 }} />
                </div>
                <div style={{ display: 'flex', gap: 12, justifyContent: 'flex-end' }}>
                  <button type="button" className="btn btn-secondary" onClick={() => setShowCreate(false)}>Cancel</button>
                  <button type="submit" className="btn btn-primary" disabled={creating}>{creating ? 'Registering...' : 'Register Model'}</button>
                </div>
              </form>
            </div>
          </div>
        )}

        {/* Models Table */}
        {models.length > 0 ? (
          <div className="table-container">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Type</th>
                  <th>Framework</th>
                  <th>Risk Level</th>
                  <th>Status</th>
                  <th>Updated</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {models.map(m => (
                  <tr key={m.id}>
                    <td style={{ fontWeight: 600 }}>
                      {m.name} <span style={{ color: 'var(--text-muted)', fontSize: 12 }}>v{m.version}</span>
                    </td>
                    <td>{m.model_type || '—'}</td>
                    <td>{m.framework || '—'}</td>
                    <td><span className={`badge badge-${m.risk_level}`}>{m.risk_level.replace('_', ' ')}</span></td>
                    <td><span className={`badge badge-${m.status}`}>{m.status}</span></td>
                    <td style={{ color: 'var(--text-muted)', fontSize: 13 }}>{new Date(m.updated_at).toLocaleDateString()}</td>
                    <td>
                      <button className="btn btn-sm btn-secondary" onClick={() => navigate(`/models/${m.id}`)}>View →</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="card" style={{ textAlign: 'center', padding: '60px 40px' }}>
            <p style={{ fontSize: 48, marginBottom: 16 }}>🤖</p>
            <h3 style={{ fontSize: 20, fontWeight: 700, marginBottom: 8 }}>No AI Models Registered</h3>
            <p style={{ color: 'var(--text-muted)', marginBottom: 24 }}>Start by registering your first AI system for EU AI Act compliance tracking.</p>
            <button className="btn btn-primary" onClick={() => setShowCreate(true)}>+ Register Your First Model</button>
          </div>
        )}
      </div>
    </div>
  );
}
