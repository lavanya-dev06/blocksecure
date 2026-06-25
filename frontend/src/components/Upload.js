import React, { useState } from "react";
import axios from "axios";

const API = "http://localhost:5000/api";

const steps = [
  { id: 1, label: "Select file", icon: "📁" },
  { id: 2, label: "Encrypt with AES-256", icon: "🔐" },
  { id: 3, label: "Upload to IPFS", icon: "🌐" },
  { id: 4, label: "Store CID on blockchain", icon: "⛓️" },
  { id: 5, label: "Generate ZK credential", icon: "🕵️" },
];

export default function Upload() {
  const [file, setFile] = useState(null);
  const [currentStep, setCurrentStep] = useState(0);
  const [uploading, setUploading] = useState(false);
  const [done, setDone] = useState(false);
  const [fileId, setFileId] = useState(null);
  const [txHash, setTxHash] = useState(null);
  const [grantAddress, setGrantAddress] = useState("");
  const [grantStatus, setGrantStatus] = useState(null);
  const [grantLoading, setGrantLoading] = useState(false);
  const [contractReady, setContractReady] = useState(false);
  const [deploying, setDeploying] = useState(false);

  // Deploy contract
  const deployContract = async () => {
    setDeploying(true);
    try {
      const res = await axios.post(`${API}/deploy`);
      if (res.data.success) {
        setContractReady(true);
        alert(`Contract deployed at: ${res.data.address}`);
      }
    } catch (err) {
      alert("Deploy failed: " + (err.response?.data?.error || err.message));
    }
    setDeploying(false);
  };

  const handleFile = (e) => {
    setFile(e.target.files[0]);
    setCurrentStep(0);
    setDone(false);
    setGrantStatus(null);
    setFileId(null);
  };

  const handleUpload = async () => {
    if (!file) return;
    setUploading(true);

    // Simulate encrypt + IPFS steps
    for (let i = 1; i <= 3; i++) {
      setCurrentStep(i);
      await new Promise((r) => setTimeout(r, 1000));
    }

    // Step 4 - Store on blockchain
    setCurrentStep(4);
    try {
      const res = await axios.post(`${API}/upload`, {
        fileCID: "QmTestFileCID_" + file.name,
        metaCID: "QmTestMetaCID_" + file.name,
        fileHash: "hash_" + Date.now(),
      });

      if (res.data.success) {
        setFileId(res.data.fileId);
        setTxHash(res.data.txHash);
      }
    } catch (err) {
      alert("Blockchain upload failed: " + (err.response?.data?.error || err.message));
      setUploading(false);
      return;
    }

    // Step 5 - ZK credential
    setCurrentStep(5);
    await new Promise((r) => setTimeout(r, 1000));

    setUploading(false);
    setDone(true);
  };

  const handleGrantAccess = async () => {
    if (!grantAddress || !fileId) return;
    setGrantLoading(true);
    setGrantStatus(null);

    try {
      const res = await axios.post(`${API}/grant-access`, {
        fileId: fileId,
        toAddress: grantAddress,
      });

      if (res.data.success) {
        setGrantStatus({
          success: true,
          message: `Access granted! TX: ${res.data.txHash.slice(0, 20)}...`,
        });
      }
    } catch (err) {
      setGrantStatus({
        success: false,
        message: err.response?.data?.error || "Grant failed",
      });
    }

    setGrantLoading(false);
  };

  return (
    <div>
      <h2 style={{ marginBottom: 24, fontSize: 24 }}>Upload File</h2>

      {/* Deploy contract button */}
      <div className="card">
        <h3>Blockchain Status</h3>
        <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
          <span className={`badge ${contractReady ? "badge-success" : "badge-warning"}`}>
            {contractReady ? "✅ Contract Ready" : "⚠️ Not Deployed"}
          </span>
          {!contractReady && (
            <button
              className="btn btn-primary"
              onClick={deployContract}
              disabled={deploying}
            >
              {deploying ? "Deploying..." : "🚀 Deploy Contract"}
            </button>
          )}
        </div>
      </div>

      {/* Upload area */}
      <div className="card">
        <h3>Select File to Secure</h3>
        <label className="upload-area" style={{ display: "block" }}>
          <input type="file" style={{ display: "none" }} onChange={handleFile} />
          <div style={{ fontSize: 40 }}>📤</div>
          <div style={{ color: "white", marginTop: 8 }}>
            {file ? file.name : "Click to select a file"}
          </div>
          <p>Supports PDF, DOCX, images, and more</p>
        </label>
        {file && (
          <div style={{ marginTop: 16 }}>
            <button
              className="btn btn-primary"
              onClick={handleUpload}
              disabled={uploading || !contractReady}
            >
              {uploading ? "Processing..." : "🚀 Encrypt & Upload"}
            </button>
            {!contractReady && (
              <span style={{ marginLeft: 12, fontSize: 12, color: "#f59e0b" }}>
                Deploy contract first
              </span>
            )}
          </div>
        )}
      </div>

      {/* Progress */}
      {currentStep > 0 && (
        <div className="card">
          <h3>Upload Progress</h3>
          <div className="steps">
            {steps.map((step) => {
              const status =
                step.id < currentStep ? "done" :
                step.id === currentStep ? "active" : "pending";
              return (
                <div className="step" key={step.id}>
                  <div className={`step-icon ${status}`}>{step.icon}</div>
                  <div className={`step-label ${status}`}>{step.label}</div>
                  {status === "done" && (
                    <span style={{ marginLeft: "auto", color: "#10b981" }}>✅</span>
                  )}
                  {status === "active" && (
                    <span style={{ marginLeft: "auto", color: "#7c6aff" }}>⏳</span>
                  )}
                </div>
              );
            })}
          </div>
          <div className="progress-bar" style={{ marginTop: 16 }}>
            <div
              className="progress-fill"
              style={{ width: `${(currentStep / steps.length) * 100}%` }}
            />
          </div>
        </div>
      )}

      {/* Success + Grant Access */}
      {done && (
        <div className="card">
          <h3>✅ File Secured on Blockchain!</h3>
          <div className="file-item">
            <div className="file-info">
              <div className="name">📄 {file.name}</div>
              <div className="cid">
                File ID: {fileId} · TX: {txHash?.slice(0, 20)}...
              </div>
            </div>
            <span className="badge badge-success">🔒 On-chain</span>
          </div>

          {/* Grant access */}
          <div style={{ marginTop: 24 }}>
            <h3>Grant Blockchain Access</h3>
            <p style={{ fontSize: 12, color: "#6b7280", marginBottom: 12 }}>
              Enter a wallet address to grant them access on the smart contract.
            </p>
            <input
              type="text"
              placeholder="0x742d35Cc6634C0532925a3b8D4C9B7d8e3f1a2b"
              value={grantAddress}
              onChange={(e) => setGrantAddress(e.target.value)}
            />
            <button
              className="btn btn-primary"
              onClick={handleGrantAccess}
              disabled={grantLoading || !grantAddress}
            >
              {grantLoading ? "Granting..." : "🔑 Grant Access"}
            </button>

            {grantStatus && (
              <div
                style={{
                  marginTop: 12,
                  padding: 12,
                  borderRadius: 8,
                  background: grantStatus.success ? "#10b98122" : "#ef444422",
                  color: grantStatus.success ? "#10b981" : "#ef4444",
                  fontSize: 13,
                }}
              >
                {grantStatus.success ? "✅ " : "❌ "}{grantStatus.message}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}