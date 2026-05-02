import React, { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import api from '../api/client';

interface AIModel { id: number; name: string; version: string; description: string; model_type: string; framework: string; intended_purpose: string; risk_level: string; status: string; accuracy_score: number | null; training_data_description: string; created_at: string; }
interface RiskAssessment { id: number; risk_level: string; ai_analysis: string; recommendations: string[]; assessed_by: string; created_at: string; }
interface BiasReport { id: number; dataset_name: string; statistical_parity: number; equalized_odds: number; disparate_impact: number; overall_score: string; ai_interpretation: string; created_at: string; }
interface ComplianceReport { id: number; content_markdown: string; eu_articles_covered: string[]; created_at: string; }
interface DriftRecord { id: number; metric_name: string; baseline_value: number; current_value: number; drift_score: number; alert_level: string; recorded_at: string; }
interface OversightLog { id: number; action: string; decision: string; reasoning: string; human_override: boolean; created_at: string; }

type Tab = 'overview' | 'risk' | 'bias' | 'compliance' | 'drift' | 'oversight';

export default function ModelDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [model, setModel] = useState<AIModel | null>(null);
  const [tab, setTab] = useState<Tab>('overview');
  const [loading, setLoading] = useState(true);

  // Tab data
  const [risks, setRisks] = useState<RiskAssessment[]>([]);
  const [biasReports, setBiasReports] = useState<BiasReport[]>([]);
  const [complianceReports, setComplianceReports] = useState<ComplianceReport[]>([]);
  const [driftRecords, setDriftRecords] = useState<DriftRecord[]>([]);
  const [oversightLogs, setOversightLogs] = useState<OversightLog[]>([]);

  // Loading states
  const [runningRisk, setRunningRisk] = useState(false);
  const [runningBias, setRunningBias] = useState(false);
  const [runningCompliance, setRunningCompliance] = useState(false);

  useEffect(() => {
    api.get(`/models/${id}`).then(res => setModel(res.data)).finally(() => setLoading(false));
  }, [id]);

  const loadTabData = (t: Tab) => {
    setTab(t);
    if (t === 'risk') api.get(`/models/${id}/risk`).then(r => setRisks(r.data));
    if (t === 'bias') api.get(`/models/${id}/bias`).then(r => setBiasReports(r.data));
    if (t === 'compliance') api.get(`/models/${id}/compliance`).then(r => setComplianceReports(r.data));
    if (t === 'drift') api.get(`/models/${id}/drift`).then(r => setDriftRecords(r.data));
    if (t === 'oversight') api.get(`/models/${id}/oversight`).then(r => setOversightLogs(r.data));
  };

  const runRiskAssessment = async () => {
    setRunningRisk(true);
    try {
      const answers = {
        sector: model?.model_type || 'general',
        affects_fundamental_rights: 'potentially',
        processes_personal_data: 'yes',
        autonomous_decisions: 'partially',
        human_oversight_available: 'yes',
        training_data_representative: 'partially',
        deployed_in_eu: 'yes',
        purpose: model?.intended_purpose || '',
      };
      await api.post(`/models/${id}/risk`, { questionnaire_answers: answers });
      api.get(`/models/${id}/risk`).then(r => setRisks(r.data));
      api.get(`/models/${id}`).then(r => setModel(r.data));
    } catch { alert('Risk assessment failed'); }
    finally { setRunningRisk(false); }
  };

  const runBiasCheck = async () => {
    setRunningBias(true);
    try {
      await api.post(`/models/${id}/bias`, {
        dataset_name: 'sample_evaluation_data',
        protected_attributes: ['gender', 'age_group'],
        target_column: 'target',
        predictions_column: 'prediction',
      });
      api.get(`/models/${id}/bias`).then(r => setBiasReports(r.data));
    } catch { alert('Bias check failed'); }
    finally { setRunningBias(false); }
  };

  const generateCompliance = async () => {
    setRunningCompliance(true);
    try {
      await api.post(`/models/${id}/compliance`);
      api.get(`/models/${id}/compliance`).then(r => setComplianceReports(r.data));
    } catch { alert('Report generation failed'); }
    finally { setRunningCompliance(false); }
  };

  if (loading || !model) return <div className="loading-page"><div className="loading-spinner" /></div>;

  const tabs: { key: Tab; icon: string; label: string }[] = [
    { key: 'overview', icon: '📋', label: 'Overview' },
    { key: 'risk', icon: '⚖️', label: 'Risk' },
    { key: 'bias', icon: '🔍', label: 'Bias' },
    { key: 'compliance', icon: '📄', label: 'Compliance' },
    { key: 'drift', icon: '📈', label: 'Drift' },
    { key: 'oversight', icon: '👁️', label: 'Oversight' },
  ];

  return (
    <div className="fade-in">
      <div className="page-header">
        <h1 className="page-title">{model.name} <span style={{ fontSize: 16, color: 'var(--text-muted)' }}>v{model.version}</span></h1>
        <p className="page-subtitle">{model.intended_purpose || model.description || 'No description'}</p>
        <div style={{ display: 'flex', gap: 8, marginTop: 12 }}>
          <span className={`badge badge-${model.risk_level}`}>Risk: {model.risk_level.replace('_', ' ')}</span>
          <span className={`badge badge-${model.status}`}>{model.status}</span>
          {model.framework && <span className="badge badge-registered">{model.framework}</span>}
          {model.model_type && <span className="badge badge-registered">{model.model_type}</span>}
        </div>
      </div>

      {/* Tabs */}
      <div style={{ display: 'flex', borderBottom: '1px solid var(--border-color)', background: 'var(--bg-secondary)', padding: '0 32px' }}>
        {tabs.map(t => (
          <button
            key={t.key}
            onClick={() => loadTabData(t.key)}
            style={{
              padding: '12px 20px', border: 'none', background: 'transparent', cursor: 'pointer',
              color: tab === t.key ? 'var(--accent-primary)' : 'var(--text-muted)',
              borderBottom: tab === t.key ? '2px solid var(--accent-primary)' : '2px solid transparent',
              fontFamily: 'inherit', fontSize: 14, fontWeight: 600, display: 'flex', alignItems: 'center', gap: 6,
              transition: 'all 150ms ease',
            }}
          >
            <span>{t.icon}</span> {t.label}
          </button>
        ))}
      </div>

      <div className="page-body">
        {/* Overview Tab */}
        {tab === 'overview' && (
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
            <div className="card">
              <div className="card-title" style={{ marginBottom: 16 }}>Model Details</div>
              <div style={{ display: 'grid', gap: 12 }}>
                {[
                  ['Type', model.model_type], ['Framework', model.framework],
                  ['Accuracy', model.accuracy_score ? `${(model.accuracy_score * 100).toFixed(1)}%` : 'N/A'],
                  ['Registered', new Date(model.created_at).toLocaleDateString()],
                ].map(([label, value]) => (
                  <div key={String(label)} style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 0', borderBottom: '1px solid var(--border-color)' }}>
                    <span style={{ color: 'var(--text-muted)', fontSize: 13 }}>{label}</span>
                    <span style={{ fontWeight: 600, fontSize: 14 }}>{value || '—'}</span>
                  </div>
                ))}
              </div>
            </div>
            <div className="card">
              <div className="card-title" style={{ marginBottom: 16 }}>Quick Actions</div>
              <div style={{ display: 'grid', gap: 12 }}>
                <button className="btn btn-primary" onClick={() => loadTabData('risk')}>⚖️ Run Risk Assessment</button>
                <button className="btn btn-secondary" onClick={() => loadTabData('bias')}>🔍 Check Bias</button>
                <button className="btn btn-secondary" onClick={() => loadTabData('compliance')}>📄 Generate Compliance Report</button>
              </div>
            </div>
          </div>
        )}

        {/* Risk Tab */}
        {tab === 'risk' && (
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
              <h2 style={{ fontSize: 18, fontWeight: 700 }}>⚖️ Risk Assessment</h2>
              <button className="btn btn-primary" onClick={runRiskAssessment} disabled={runningRisk}>
                {runningRisk ? '🔄 Analyzing with Gemini...' : '▶ Run Assessment'}
              </button>
            </div>
            {risks.map(r => (
              <div key={r.id} className="card" style={{ marginBottom: 16 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 12 }}>
                  <span className={`badge badge-${r.risk_level}`} style={{ fontSize: 14, padding: '6px 16px' }}>
                    {r.risk_level.toUpperCase()} RISK
                  </span>
                  <span style={{ color: 'var(--text-muted)', fontSize: 13 }}>{new Date(r.created_at).toLocaleString()} — {r.assessed_by}</span>
                </div>
                <div style={{ marginBottom: 16 }}>
                  <h4 style={{ fontSize: 14, fontWeight: 600, color: 'var(--text-secondary)', marginBottom: 8 }}>AI Analysis</h4>
                  <p style={{ lineHeight: 1.8, color: 'var(--text-primary)' }}>{r.ai_analysis}</p>
                </div>
                {r.recommendations.length > 0 && (
                  <div>
                    <h4 style={{ fontSize: 14, fontWeight: 600, color: 'var(--text-secondary)', marginBottom: 8 }}>Recommendations</h4>
                    <ul style={{ paddingLeft: 20 }}>
                      {r.recommendations.map((rec, i) => <li key={i} style={{ marginBottom: 4, lineHeight: 1.6 }}>{rec}</li>)}
                    </ul>
                  </div>
                )}
              </div>
            ))}
            {risks.length === 0 && <div className="card" style={{ textAlign: 'center', padding: 40, color: 'var(--text-muted)' }}>No risk assessments yet. Click "Run Assessment" to analyze with Gemini AI.</div>}
          </div>
        )}

        {/* Bias Tab */}
        {tab === 'bias' && (
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
              <h2 style={{ fontSize: 18, fontWeight: 700 }}>🔍 Bias Detection</h2>
              <button className="btn btn-primary" onClick={runBiasCheck} disabled={runningBias}>
                {runningBias ? '🔄 Analyzing bias...' : '▶ Run Bias Check'}
              </button>
            </div>
            {biasReports.map(b => (
              <div key={b.id} className="card" style={{ marginBottom: 16 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
                  <span className={`badge badge-${b.overall_score}`} style={{ fontSize: 14, padding: '6px 16px' }}>{b.overall_score.toUpperCase()}</span>
                  <span style={{ color: 'var(--text-muted)', fontSize: 13 }}>{new Date(b.created_at).toLocaleString()}</span>
                </div>
                <div className="stats-grid" style={{ marginBottom: 16 }}>
                  <div className="stat-card blue">
                    <div className="stat-label">Statistical Parity</div>
                    <div className="stat-value" style={{ fontSize: 22 }}>{b.statistical_parity.toFixed(4)}</div>
                  </div>
                  <div className="stat-card amber">
                    <div className="stat-label">Equalized Odds</div>
                    <div className="stat-value" style={{ fontSize: 22 }}>{b.equalized_odds.toFixed(4)}</div>
                  </div>
                  <div className="stat-card green">
                    <div className="stat-label">Disparate Impact</div>
                    <div className="stat-value" style={{ fontSize: 22 }}>{b.disparate_impact.toFixed(4)}</div>
                  </div>
                </div>
                {b.ai_interpretation && (
                  <div>
                    <h4 style={{ fontSize: 14, fontWeight: 600, color: 'var(--text-secondary)', marginBottom: 8 }}>Gemini AI Interpretation</h4>
                    <p style={{ lineHeight: 1.8, whiteSpace: 'pre-wrap' }}>{b.ai_interpretation}</p>
                  </div>
                )}
              </div>
            ))}
            {biasReports.length === 0 && <div className="card" style={{ textAlign: 'center', padding: 40, color: 'var(--text-muted)' }}>No bias reports yet. Click "Run Bias Check" to analyze fairness metrics.</div>}
          </div>
        )}

        {/* Compliance Tab */}
        {tab === 'compliance' && (
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
              <h2 style={{ fontSize: 18, fontWeight: 700 }}>📄 EU AI Act Compliance Reports</h2>
              <button className="btn btn-primary" onClick={generateCompliance} disabled={runningCompliance}>
                {runningCompliance ? '🔄 Gemini generating report...' : '▶ Generate Report'}
              </button>
            </div>
            {complianceReports.map(c => (
              <div key={c.id} className="card" style={{ marginBottom: 16 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 12 }}>
                  <div style={{ display: 'flex', gap: 6 }}>
                    {c.eu_articles_covered.map(a => <span key={a} className="badge badge-assessed">{a}</span>)}
                  </div>
                  <span style={{ color: 'var(--text-muted)', fontSize: 13 }}>{new Date(c.created_at).toLocaleString()}</span>
                </div>
                <div className="markdown-content" dangerouslySetInnerHTML={{ __html: simpleMarkdown(c.content_markdown) }} />
              </div>
            ))}
            {complianceReports.length === 0 && <div className="card" style={{ textAlign: 'center', padding: 40, color: 'var(--text-muted)' }}>No compliance reports yet. Click "Generate Report" to create EU AI Act documentation via Gemini.</div>}
          </div>
        )}

        {/* Drift Tab */}
        {tab === 'drift' && (
          <div>
            <h2 style={{ fontSize: 18, fontWeight: 700, marginBottom: 16 }}>📈 Drift Monitoring</h2>
            {driftRecords.length > 0 ? (
              <div className="table-container">
                <table className="data-table">
                  <thead><tr><th>Metric</th><th>Baseline</th><th>Current</th><th>Drift</th><th>Alert</th><th>Recorded</th></tr></thead>
                  <tbody>
                    {driftRecords.map(d => (
                      <tr key={d.id}>
                        <td style={{ fontWeight: 600 }}>{d.metric_name}</td>
                        <td>{d.baseline_value.toFixed(4)}</td>
                        <td>{d.current_value.toFixed(4)}</td>
                        <td>{(d.drift_score * 100).toFixed(1)}%</td>
                        <td><span className={`badge badge-${d.alert_level}`}>{d.alert_level}</span></td>
                        <td style={{ color: 'var(--text-muted)', fontSize: 13 }}>{new Date(d.recorded_at).toLocaleString()}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <div className="card" style={{ textAlign: 'center', padding: 40, color: 'var(--text-muted)' }}>No drift records. Drift data is logged via API.</div>
            )}
          </div>
        )}

        {/* Oversight Tab */}
        {tab === 'oversight' && (
          <div>
            <h2 style={{ fontSize: 18, fontWeight: 700, marginBottom: 16 }}>👁️ Human Oversight Log</h2>
            {oversightLogs.length > 0 ? (
              <div className="table-container">
                <table className="data-table">
                  <thead><tr><th>Action</th><th>Decision</th><th>Override?</th><th>Reasoning</th><th>Date</th></tr></thead>
                  <tbody>
                    {oversightLogs.map(o => (
                      <tr key={o.id}>
                        <td style={{ fontWeight: 600 }}>{o.action}</td>
                        <td>{o.decision}</td>
                        <td>{o.human_override ? '⚠️ Yes' : '✅ No'}</td>
                        <td style={{ maxWidth: 300, overflow: 'hidden', textOverflow: 'ellipsis' }}>{o.reasoning || '—'}</td>
                        <td style={{ color: 'var(--text-muted)', fontSize: 13 }}>{new Date(o.created_at).toLocaleString()}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <div className="card" style={{ textAlign: 'center', padding: 40, color: 'var(--text-muted)' }}>No oversight logs. Human decisions are logged via API.</div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

// Simple markdown-to-HTML converter
function simpleMarkdown(md: string): string {
  return md
    .replace(/^### (.*$)/gm, '<h3>$1</h3>')
    .replace(/^## (.*$)/gm, '<h2>$1</h2>')
    .replace(/^# (.*$)/gm, '<h1>$1</h1>')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/^- (.*$)/gm, '<li>$1</li>')
    .replace(/^(\d+)\. (.*$)/gm, '<li>$2</li>')
    .replace(/(<li>.*<\/li>)/gs, '<ul>$1</ul>')
    .replace(/<\/ul>\s*<ul>/g, '')
    .replace(/\n\n/g, '<br/><br/>')
    .replace(/\n/g, '<br/>');
}
