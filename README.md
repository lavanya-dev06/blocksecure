# BlockSecure 

A Decentralized and Privacy-Preserving Framework for Secure Digital Information Storage.

## Features
-  Post-quantum encryption (AES-256 + RSA-OAEP)
-  Decentralized storage via IPFS
-  Blockchain ownership on Polygon
-  Zero-Knowledge Proof access control
-  AI-powered anomaly detection
-  React dashboard

## Tech Stack
| Layer | Technology |
|---|---|
| Blockchain | Polygon (Solidity + Hardhat) |
| Storage | IPFS via Pinata |
| Encryption | AES-256 + RSA-OAEP |
| ZKP | snarkjs + circom |
| AI | scikit-learn (Isolation Forest) |
| Frontend | React.js |
| Backend | Node.js + Express |

## Setup & Installation

### Prerequisites
- Node.js v24+
- Python 3.14+
- Git

### Installation

1. Clone the repository
\```bash
git clone https://github.com/YOUR_USERNAME/blocksecure.git
cd blocksecure
\```

2. Install Node dependencies
\```bash
npm install
\```

3. Install frontend dependencies
\```bash
cd frontend
npm install
cd ..
\```

4. Set up Python environment
\```bash
python -m venv venv
venv\Scripts\activate
pip install pycryptodome requests python-dotenv scikit-learn numpy pandas flask flask-cors joblib
\```

5. Configure environment variables
\```bash
cp .env.example .env
# Fill in your Pinata API keys
\```

## Running the Project

Open 4 terminals:

**Terminal 1 — Blockchain:**
\```bash
npx hardhat node
\```

**Terminal 2 — Backend API:**
\```bash
node api/server.js
\```

**Terminal 3 — Python:**
\```bash
venv\Scripts\activate
\```

**Terminal 4 — Frontend:**
\```bash
cd frontend
npm start
\```

Open http://localhost:3000

## Project Structure
\```
blocksecure/
├── blockchain/     # Solidity smart contracts
├── encryption/     # Post-quantum encryption module
├── ipfs/          # IPFS upload/download
├── zkp/           # Zero-knowledge proofs
├── ai/            # AI anomaly detection
├── frontend/      # React dashboard
└── api/           # Node.js backend
\```

## Security Features
- Files encrypted before leaving your device
- Private keys never shared or uploaded
- Blockchain provides tamper-proof ownership
- ZKP proves access without revealing identity
- AI blocks brute force and anomalous access

## Future Work
- Hardware Security Module (HSM) for key storage
- Full Kyber post-quantum key encapsulation
- Real Polygon mainnet deployment
- Mobile app interface
