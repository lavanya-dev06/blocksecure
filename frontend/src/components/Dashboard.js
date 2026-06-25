import React from "react";

const files = [
  { name: "medical_record.pdf", cid: "QmX9k2...3f8a", status: "encrypted", size: "2.4 MB" },
  { name: "legal_contract.docx", cid: "QmP4n7...1c2b", status: "encrypted", size: "1.1 MB" },
  { name: "certificate.pdf", cid: "QmR8m3...9d4e", status: "encrypted", size: "0.8 MB" },
];

export default function Dashboard() {
  return (
    <div>
      <h2 style={{ marginBottom: 24, fontSize: 24 }}>Dashboard</h2>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="number">3</div>
          <div className="label">Files Stored</div>
        </div>
        <div className="stat-card">
          <div className="number" style={{ color: "#10b981" }}>100%</div>
          <div className="label">Encrypted</div>
        </div>
        <div className="stat-card">
          <div className="number" style={{ color: "#f59e0b" }}>2</div>
          <div className="label">Access Grants</div>
        </div>
        <div className="stat-card">
          <div className="number" style={{ color: "#ef4444" }}>3</div>
          <div className="label">Threats Blocked</div>
        </div>
      </div>

      <div className="card">
        <h3>System Status</h3>
        <div className="steps">
          {[
            { icon: "🔐", label: "Post-Quantum Encryption", sub: "AES-256 + RSA-OAEP active" },
            { icon: "🌐", label: "IPFS Storage", sub: "Connected to Pinata network" },
            { icon: "⛓️", label: "Blockchain", sub: "Contract deployed on Polygon" },
            { icon: "🕵️", label: "Zero-Knowledge Proofs", sub: "Privacy-preserving access active" },
            { icon: "🤖", label: "AI Anomaly Detection", sub: "Isolation Forest model running" },
          ].map((item, i) => (
            <div className="step" key={i}>
              <div className="step-icon done">{item.icon}</div>
              <div>
                <div className="step-label done">{item.label}</div>
                <div style={{ fontSize: 11, color: "#6b7280" }}>{item.sub}</div>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="card">
        <h3>Your Files</h3>
        {files.map((file, i) => (
          <div className="file-item" key={i}>
            <div className="file-info">
              <div className="name">📄 {file.name}</div>
              <div className="cid">CID: {file.cid} · {file.size}</div>
            </div>
            <span className="badge badge-success">🔒 {file.status}</span>
          </div>
        ))}
      </div>
    </div>
  );
}