import React, { useState } from "react";

const initialAlerts = [
  { type: "anomaly", user: "attacker_001", action: "BLOCKED", reason: "Unusual hour, high frequency, mass file access", time: "2 mins ago", score: -0.205 },
  { type: "anomaly", user: "attacker_002", action: "BLOCKED", reason: "High failure rate, brute force detected", time: "15 mins ago", score: -0.178 },
  { type: "normal",  user: "doctor_001",   action: "ALLOWED", reason: "Normal business hours access", time: "1 hour ago", score: 0.097 },
  { type: "anomaly", user: "attacker_003", action: "BLOCKED", reason: "Mass file access, rapid repeated requests", time: "3 hours ago", score: -0.192 },
];

export default function Security() {
  const [alerts, setAlerts] = useState(initialAlerts);
  const [simulating, setSimulating] = useState(false);

  const simulateAttack = async () => {
    setSimulating(true);
    await new Promise((r) => setTimeout(r, 1500));
    const newAlert = {
      type: "anomaly",
      user: `attacker_0${Math.floor(Math.random() * 99)}`,
      action: "BLOCKED",
      reason: "AI detected suspicious pattern — rapid access attempt",
      time: "just now",
      score: -((Math.random() * 0.3 + 0.1).toFixed(3)),
    };
    setAlerts((prev) => [newAlert, ...prev]);
    setSimulating(false);
  };

  const blocked = alerts.filter((a) => a.type === "anomaly").length;
  const allowed = alerts.filter((a) => a.type === "normal").length;

  return (
    <div>
      <h2 style={{ marginBottom: 24, fontSize: 24 }}>AI Security Monitor</h2>

      <div className="stats-grid" style={{ gridTemplateColumns: "repeat(3, 1fr)" }}>
        <div className="stat-card">
          <div className="number">{alerts.length}</div>
          <div className="label">Total Events</div>
        </div>
        <div className="stat-card">
          <div className="number" style={{ color: "#ef4444" }}>{blocked}</div>
          <div className="label">Threats Blocked</div>
        </div>
        <div className="stat-card">
          <div className="number" style={{ color: "#10b981" }}>{allowed}</div>
          <div className="label">Allowed Access</div>
        </div>
      </div>

      <div className="card">
        <h3>Simulate Attack</h3>
        <p style={{ color: "#6b7280", fontSize: 13, marginBottom: 16 }}>
          Test the AI anomaly detection by simulating an attack attempt.
        </p>
        <button
          className="btn btn-danger"
          onClick={simulateAttack}
          disabled={simulating}
        >
          {simulating ? "⏳ Detecting..." : "🚨 Simulate Attack"}
        </button>
      </div>

      <div className="card">
        <h3>Access Log</h3>
        {alerts.map((alert, i) => (
          <div className={`alert-item ${alert.type === "normal" ? "normal" : ""}`} key={i}>
            <div style={{ fontSize: 24 }}>
              {alert.type === "anomaly" ? "🚨" : "✅"}
            </div>
            <div style={{ flex: 1 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <span style={{ fontWeight: 600, fontSize: 14 }}>{alert.user}</span>
                <span className={`badge ${alert.action === "BLOCKED" ? "badge-danger" : "badge-success"}`}>
                  {alert.action}
                </span>
                <span style={{ marginLeft: "auto", fontSize: 12, color: "#6b7280" }}>
                  Score: {alert.score}
                </span>
              </div>
              <div style={{ fontSize: 12, color: "#9ca3af", marginTop: 4 }}>{alert.reason}</div>
              <div className="alert-time">{alert.time}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}