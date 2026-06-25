export default {
  solidity: "0.8.20",
  paths: {
    sources: "./blockchain/contracts",
    tests: "./blockchain/test",
    scripts: "./blockchain/scripts",
    artifacts: "./blockchain/artifacts",
    cache: "./blockchain/cache",
  },
  networks: {
    mumbai: {
      type: "http",
      url: process.env.POLYGON_RPC_URL ?? "https://rpc-mumbai.maticvigil.com",
    },
  },
};