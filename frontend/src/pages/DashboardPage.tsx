import React, { useEffect, useState } from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, BarChart, Bar, XAxis, YAxis, CartesianGrid } from 'recharts';
import api from '../api/client';

interface DashboardData {
  total_models: number;
  risk_breakdown: Record<string, number>;
  compliance_score: number;
  active_alerts: number;
  recent_activity: Array<{ type: string; name: string; status: string; risk_level: string; timestamp: string }>;
}

const RISK_COLORS: Record<string, string> = {
  unacceptable: '#ef4444',
  high: '#f87171',
  limited: '#fbbf24',
  minimal: '#34d399',
  not_assessed: '#64748b',
};

export default function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get('/dashboard/summary')
      .then(res => setData(res.data))
      .catch(() => setData({
        total_models: 0,
        risk_breakdown: { unacceptable: 0, high: 0, limited: 0, minimal: 0, not_assessed: 0 },
        compliance_score: 0,
        active_alerts: 0,
        recent_activity: [],
      }))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="loading-page"><div className="loading-spinner" /><p>Loading dashboard...</p></div>;
  if (!data) return null;

  const riskPieData = Object.entries(data.risk_breakdown)
    .filter(([, v]) => v > 0)
    .map(([name, value]) => ({ name, value }));

  const riskBarData = Object.entries(data.risk_breakdown).map(([name, value]) => ({ name, value }));

  return (
    <div className="fade-in">
      <div className="page-header">
        <h1 className="page-title">🛡️ Dashboard</h1>
        <p className="page-subtitle">EU AI Act Compliance Overview — Monitor your AI systems' governance status</p>
      </div>

      <div className="page-body">
        {/* Stats Grid */}
        <div className="stats-grid">
          <div className="stat-card blue">
            <div className="stat-icon">🤖</div>
            <div className="stat-value">{data.total_models}</div>
            <div className="stat-label">Registered AI Models</div>
          </div>

          <div className="stat-card green">
            <div className="stat-icon">✅</div>
            <div className="stat-value">{data.compliance_score}%</div>
            <div className="stat-label">Compliance Score</div>
          </div>

          <div className="stat-card amber">
            <div className="stat-icon">⚠️</div>
            <div className="stat-value">{data.active_alerts}</div>
            <div className="stat-label">Active Alerts</div>
          </div>

          <div className="stat-card purple">
            <div className="stat-icon">📋</div>
            <div className="stat-value">{data.risk_breakdown.high + data.risk_breakdown.unacceptable}</div>
            <div className="stat-label">High Risk Systems</div>
          </div>
        </div>

        {/* Charts Row */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px', marginBottom: '24px' }}>
          {/* Risk Breakdown Pie */}
          <div className="card">
            <div className="card-header">
              <span className="card-title">Risk Level Distribution</span>
            </div>
            {riskPieData.length > 0 ? (
              <ResponsiveContainer width="100%" height={220}>
                <PieChart>
                  <Pie
                    data={riskPieData}
                    cx="50%"
                    cy="50%"
                    innerRadius={50}
                    outerRadius={85}
                    paddingAngle={3}
                    dataKey="value"
                  >
                    {riskPieData.map((entry) => (
                      <Cell key={entry.name} fill={RISK_COLORS[entry.name] || '#64748b'} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{ background: '#1a2035', border: '1px solid #1e293b', borderRadius: 8, color: '#f1f5f9' }}
                  />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div style={{ textAlign: 'center', padding: '40px', color: 'var(--text-muted)' }}>
                No models registered yet
              </div>
            )}
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '12px', justifyContent: 'center', marginTop: '8px' }}>
              {Object.entries(RISK_COLORS).map(([level, color]) => (
                <div key={level} style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '12px', color: 'var(--text-secondary)' }}>
                  <span style={{ width: 10, height: 10, borderRadius: '50%', background: color, display: 'inline-block' }} />
                  {level}
                </div>
              ))}
            </div>
          </div>

          {/* Risk Bar Chart */}
          <div className="card">
            <div className="card-header">
              <span className="card-title">Risk Classification</span>
            </div>
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={riskBarData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="name" tick={{ fill: '#94a3b8', fontSize: 12 }} />
                <YAxis tick={{ fill: '#94a3b8', fontSize: 12 }} allowDecimals={false} />
                <Tooltip
                  contentStyle={{ background: '#1a2035', border: '1px solid #1e293b', borderRadius: 8, color: '#f1f5f9' }}
                />
                <Bar dataKey="value" radius={[4, 4, 0, 0]}>
                  {riskBarData.map((entry) => (
                    <Cell key={entry.name} fill={RISK_COLORS[entry.name] || '#64748b'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Recent Activity */}
        <div className="card">
          <div className="card-header">
            <span className="card-title">Recent Activity</span>
          </div>
          {data.recent_activity.length > 0 ? (
            <div className="table-container" style={{ border: 'none' }}>
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Model</th>
                    <th>Status</th>
                    <th>Risk Level</th>
                    <th>Updated</th>
                  </tr>
                </thead>
                <tbody>
                  {data.recent_activity.map((item, i) => (
                    <tr key={i}>
                      <td style={{ fontWeight: 600 }}>{item.name}</td>
                      <td><span className={`badge badge-${item.status}`}>{item.status}</span></td>
                      <td><span className={`badge badge-${item.risk_level}`}>{item.risk_level}</span></td>
                      <td style={{ color: 'var(--text-muted)', fontSize: 13 }}>{new Date(item.timestamp).toLocaleString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div style={{ textAlign: 'center', padding: '40px', color: 'var(--text-muted)' }}>
              <p style={{ fontSize: 36, marginBottom: 12 }}>🛡️</p>
              <p>No activity yet. Start by registering an AI model.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
