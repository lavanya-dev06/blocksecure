import { ethers } from "ethers";
import hre from "hardhat";
import fs from "fs";
import path from "path";

async function main() {
    // Use Hardhat's local network provider directly
    const provider = new ethers.JsonRpcProvider("http://127.0.0.1:8545");

    // Read the compiled artifact
    const artifactPath = "./blockchain/artifacts/blockchain/contracts/BlockSecure.sol/BlockSecure.json";
    const artifact = JSON.parse(fs.readFileSync(artifactPath, "utf8"));

    // Get signer from local node
    const signer = await provider.getSigner(0);
    console.log("Deploying with:", await signer.getAddress());

    // Deploy
    const factory = new ethers.ContractFactory(artifact.abi, artifact.bytecode, signer);
    const contract = await factory.deploy();
    await contract.waitForDeployment();
    console.log("Contract deployed to:", await contract.getAddress(), "✅");

    // Upload file record
    const tx = await contract.uploadFile(
        "QmTestFileCID123",
        "QmTestMetaCID456",
        "abc123hash"
    );
    await tx.wait();
    console.log("File uploaded to blockchain ✅");

    // Get my files
    const myFiles = await contract.getMyFiles();
    console.log("My files:", myFiles.length, "✅");

    console.log("\nPhase 4 Complete! Smart contract working ✅");
}

main().catch(console.error);