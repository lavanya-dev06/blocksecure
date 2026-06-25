import express from "express";
import cors from "cors";
import { ethers } from "ethers";
import { readFileSync } from "fs";
import dotenv from "dotenv";
dotenv.config({ path: "../.env" });

const app = express();
app.use(cors());
app.use(express.json());

// Load contract ABI
const artifactPath = "./blockchain/artifacts/blockchain/contracts/BlockSecure.sol/BlockSecure.json";
const artifact = JSON.parse(readFileSync(artifactPath, "utf8"));

// Connect to local hardhat node
const provider = new ethers.JsonRpcProvider("http://127.0.0.1:8545");
const signer = await provider.getSigner(0);

// Contract address — paste yours here after deploying
let CONTRACT_ADDRESS = "";
let contract = null;

// ── Deploy contract ───────────────────────────────────────────
app.post("/api/deploy", async (req, res) => {
  try {
    console.log("Deploying contract...");
    const factory = new ethers.ContractFactory(
      artifact.abi,
      artifact.bytecode,
      signer
    );
    const deployed = await factory.deploy();
    await deployed.waitForDeployment();
    CONTRACT_ADDRESS = await deployed.getAddress();
    contract = new ethers.Contract(CONTRACT_ADDRESS, artifact.abi, signer);
    console.log("Deployed to:", CONTRACT_ADDRESS);
    res.json({ success: true, address: CONTRACT_ADDRESS });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// ── Upload file record ────────────────────────────────────────
app.post("/api/upload", async (req, res) => {
  try {
    const { fileCID, metaCID, fileHash } = req.body;
    if (!contract) return res.status(400).json({ error: "Contract not deployed" });

    const tx = await contract.uploadFile(fileCID, metaCID, fileHash);
    const receipt = await tx.wait();
    const fileId = receipt.logs[0]?.args?.[0] ?? 1n;

    res.json({
      success: true,
      fileId: fileId.toString(),
      txHash: receipt.hash,
    });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// ── Grant access ──────────────────────────────────────────────
app.post("/api/grant-access", async (req, res) => {
  try {
    const { fileId, toAddress } = req.body;
    if (!contract) return res.status(400).json({ error: "Contract not deployed" });
    if (!ethers.isAddress(toAddress)) return res.status(400).json({ error: "Invalid wallet address" });

    const tx = await contract.grantAccess(fileId, toAddress);
    const receipt = await tx.wait();

    res.json({
      success: true,
      txHash: receipt.hash,
      grantedTo: toAddress,
    });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// ── Revoke access ─────────────────────────────────────────────
app.post("/api/revoke-access", async (req, res) => {
  try {
    const { fileId, fromAddress } = req.body;
    if (!contract) return res.status(400).json({ error: "Contract not deployed" });

    const tx = await contract.revokeAccess(fileId, fromAddress);
    const receipt = await tx.wait();

    res.json({ success: true, txHash: receipt.hash });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// ── Check access ──────────────────────────────────────────────
app.get("/api/has-access/:fileId/:address", async (req, res) => {
  try {
    const { fileId, address } = req.params;
    if (!contract) return res.status(400).json({ error: "Contract not deployed" });

    const hasAccess = await contract.hasAccess(fileId, address);
    res.json({ hasAccess });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// ── Get my files ──────────────────────────────────────────────
app.get("/api/my-files", async (req, res) => {
  try {
    if (!contract) return res.status(400).json({ error: "Contract not deployed" });
    const files = await contract.getMyFiles();
    res.json({ files: files.map((f) => f.toString()) });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// ── Health check ──────────────────────────────────────────────
app.get("/api/status", (req, res) => {
  res.json({
    status: "running",
    contractDeployed: !!contract,
    contractAddress: CONTRACT_ADDRESS || "not deployed yet",
  });
});

app.listen(5000, () => {
  console.log("BlockSecure API running on http://localhost:5000");
});