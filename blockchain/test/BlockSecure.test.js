import hardhat from "hardhat";
import assert from "assert";
const { ethers } = hardhat;

describe("BlockSecure", function () {

    let blockSecure;
    let owner;
    let user1;

    beforeEach(async function () {
        [owner, user1] = await ethers.getSigners();
        const BlockSecure = await ethers.getContractFactory("BlockSecure");
        blockSecure = await BlockSecure.deploy();
        await blockSecure.waitForDeployment();
    });

    it("Should upload a file record", async function () {
        const tx = await blockSecure.uploadFile(
            "QmTestFileCID123",
            "QmTestMetaCID456",
            "abc123hash"
        );
        await tx.wait();
        const myFiles = await blockSecure.getMyFiles();
        assert.equal(myFiles.length, 1);
        console.log("File upload test passed ✅");
    });

    it("Should grant and check access", async function () {
        await (await blockSecure.uploadFile(
            "QmTestFileCID123",
            "QmTestMetaCID456",
            "abc123hash"
        )).wait();
        await (await blockSecure.grantAccess(1, user1.address)).wait();
        const access = await blockSecure.hasAccess(1, user1.address);
        assert.equal(access, true);
        console.log("Access grant test passed ✅");
    });

    it("Should revoke access", async function () {
        await (await blockSecure.uploadFile(
            "QmTestFileCID123",
            "QmTestMetaCID456",
            "abc123hash"
        )).wait();
        await (await blockSecure.grantAccess(1, user1.address)).wait();
        await (await blockSecure.revokeAccess(1, user1.address)).wait();
        const access = await blockSecure.hasAccess(1, user1.address);
        assert.equal(access, false);
        console.log("Access revoke test passed ✅");
    });

    it("Should deny access to unauthorized user", async function () {
        await (await blockSecure.uploadFile(
            "QmTestFileCID123",
            "QmTestMetaCID456",
            "abc123hash"
        )).wait();
        try {
            await blockSecure.connect(user1).getFile(1);
            assert.fail("Should have thrown");
        } catch (e) {
            assert.ok(e.message.includes("Access denied"));
            console.log("Access denial test passed ✅");
        }
    });
});