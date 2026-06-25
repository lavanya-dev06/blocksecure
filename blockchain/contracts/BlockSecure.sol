// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract BlockSecure {

    struct FileRecord {
        string  fileCID;
        string  metaCID;
        address owner;
        uint256 timestamp;
        bool    exists;
        string  fileHash;
    }

    struct AccessGrant {
        address grantedTo;
        bool    canAccess;
        uint256 grantedAt;
    }

    mapping(uint256 => FileRecord) private files;
    mapping(uint256 => mapping(address => AccessGrant)) private accessGrants;
    mapping(address => uint256[]) private ownerFiles;
    uint256 private fileCount;

    event FileUploaded(uint256 indexed fileId, address indexed owner, string fileCID, uint256 timestamp);
    event AccessGranted(uint256 indexed fileId, address indexed owner, address indexed grantedTo);
    event AccessRevoked(uint256 indexed fileId, address indexed owner, address indexed revokedFrom);

    modifier onlyOwner(uint256 fileId) {
        require(files[fileId].owner == msg.sender, "Not the file owner");
        _;
    }

    modifier fileExists(uint256 fileId) {
        require(files[fileId].exists, "File does not exist");
        _;
    }

    function uploadFile(
        string memory fileCID,
        string memory metaCID,
        string memory fileHash
    ) public returns (uint256) {
        fileCount++;
        uint256 fileId = fileCount;

        files[fileId] = FileRecord({
            fileCID:   fileCID,
            metaCID:   metaCID,
            owner:     msg.sender,
            timestamp: block.timestamp,
            exists:    true,
            fileHash:  fileHash
        });

        ownerFiles[msg.sender].push(fileId);
        emit FileUploaded(fileId, msg.sender, fileCID, block.timestamp);
        return fileId;
    }

    function grantAccess(
        uint256 fileId,
        address to
    ) public onlyOwner(fileId) fileExists(fileId) {
        require(to != address(0), "Invalid address");
        require(to != msg.sender, "Cannot grant access to yourself");

        accessGrants[fileId][to] = AccessGrant({
            grantedTo: to,
            canAccess: true,
            grantedAt: block.timestamp
        });

        emit AccessGranted(fileId, msg.sender, to);
    }

    function revokeAccess(
        uint256 fileId,
        address from
    ) public onlyOwner(fileId) fileExists(fileId) {
        require(accessGrants[fileId][from].canAccess, "Address does not have access");
        accessGrants[fileId][from].canAccess = false;
        emit AccessRevoked(fileId, msg.sender, from);
    }

    function getFile(
        uint256 fileId
    ) public view fileExists(fileId) returns (
        string memory fileCID,
        string memory metaCID,
        address owner,
        uint256 timestamp,
        string memory fileHash
    ) {
        require(
            files[fileId].owner == msg.sender ||
            accessGrants[fileId][msg.sender].canAccess,
            "Access denied"
        );

        FileRecord memory record = files[fileId];
        return (
            record.fileCID,
            record.metaCID,
            record.owner,
            record.timestamp,
            record.fileHash
        );
    }

    function hasAccess(
        uint256 fileId,
        address user
    ) public view fileExists(fileId) returns (bool) {
        if (files[fileId].owner == user) return true;
        return accessGrants[fileId][user].canAccess;
    }

    function getMyFiles() public view returns (uint256[] memory) {
        return ownerFiles[msg.sender];
    }

    function getTotalFiles() public view returns (uint256) {
        return fileCount;
    }
}