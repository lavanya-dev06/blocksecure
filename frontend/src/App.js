import React, { useState } from "react";
import Upload from "./components/Upload";
import Dashboard from "./components/Dashboard";
import Security from "./components/Security";
import "./App.css";

function App() {
  const [activePage, setActivePage] = useState("dashboard");

  return (
    <div className="app">
      <div className="sidebar">
        <div className="logo">
          <h2>🔐 BlockSecure</h2>
          <p>Decentralized Storage</p>
        </div>
        <nav>
          <button
            className={activePage === "dashboard" ? "active" : ""}
            onClick={() => setActivePage("dashboard")}
          >
            📊 Dashboard
          </button>
          <button
            className={activePage === "upload" ? "active" : ""}
            onClick={() => setActivePage("upload")}
          >
            📤 Upload File
          </button>
          <button
            className={activePage === "security" ? "active" : ""}
            onClick={() => setActivePage("security")}
          >
            🤖 AI Security
          </button>
        </nav>
      </div>
      <div className="main">
        {activePage === "dashboard" && <Dashboard />}
        {activePage === "upload" && <Upload />}
        {activePage === "security" && <Security />}
      </div>
    </div>
  );
}

export default App;