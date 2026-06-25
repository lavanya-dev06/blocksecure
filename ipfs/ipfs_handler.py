import os
import json
import requests
from dotenv import load_dotenv

load_dotenv(dotenv_path="../.env")

PINATA_API_KEY = os.getenv("PINATA_API_KEY")
PINATA_SECRET_KEY = os.getenv("PINATA_SECRET_KEY")
PINATA_JWT = os.getenv("PINATA_JWT")

PINATA_UPLOAD_URL = "https://api.pinata.cloud/pinning/pinFileToIPFS"
PINATA_JSON_URL = "https://api.pinata.cloud/pinning/pinJSONToIPFS"
IPFS_GATEWAY = "https://gateway.pinata.cloud/ipfs/"


def upload_encrypted_file(encrypted_file_path, meta_file_path):
    """
    Upload encrypted file and its metadata to IPFS via Pinata
    Returns CIDs for both files
    """
    print(f"Uploading encrypted file to IPFS...")

    # Step 1 - Upload the encrypted file
    file_cid = _upload_file(encrypted_file_path)
    print(f"Encrypted file CID: {file_cid}")

    # Step 2 - Upload the metadata file
    print(f"Uploading metadata to IPFS...")
    meta_cid = _upload_file(meta_file_path)
    print(f"Metadata CID: {meta_cid}")

    # Step 3 - Create a combined record
    record = {
        "file_cid": file_cid,
        "meta_cid": meta_cid,
        "file_url": f"{IPFS_GATEWAY}{file_cid}",
        "meta_url": f"{IPFS_GATEWAY}{meta_cid}",
        "encrypted_file": os.path.basename(encrypted_file_path),
    }

    # Step 4 - Save record locally
    os.makedirs("ipfs_records", exist_ok=True)
    record_name = os.path.basename(encrypted_file_path).replace(".enc", "")
    record_path = f"ipfs_records/{record_name}_ipfs_record.json"
    with open(record_path, "w") as f:
        json.dump(record, f, indent=2)

    print(f"\nIPFS record saved: {record_path}")
    print(f"File accessible at: {record['file_url']}")
    return record


def _upload_file(file_path):
    """Upload a single file to Pinata and return its CID"""
    headers = {
        "pinata_api_key": PINATA_API_KEY,
        "pinata_secret_api_key": PINATA_SECRET_KEY,
    }

    with open(file_path, "rb") as f:
        file_name = os.path.basename(file_path)
        response = requests.post(
            PINATA_UPLOAD_URL,
            files={"file": (file_name, f)},
            headers=headers,
        )

    if response.status_code == 200:
        cid = response.json()["IpfsHash"]
        return cid
    else:
        raise Exception(f"Upload failed: {response.status_code} - {response.text}")


def verify_file_on_ipfs(cid):
    """Check if a file is accessible on IPFS"""
    url = f"{IPFS_GATEWAY}{cid}"
    print(f"Verifying file on IPFS: {url}")
    response = requests.get(url, timeout=30)
    if response.status_code == 200:
        print(f"File verified on IPFS ✅")
        return True
    else:
        print(f"File not accessible yet ❌ (may take a few minutes)")
        return False


def get_file_from_ipfs(cid, output_path):
    """Download a file from IPFS by its CID"""
    url = f"{IPFS_GATEWAY}{cid}"
    print(f"Downloading from IPFS: {cid}")
    response = requests.get(url, timeout=30)
    if response.status_code == 200:
        with open(output_path, "wb") as f:
            f.write(response.content)
        print(f"Downloaded to: {output_path} ✅")
        return output_path
    else:
        raise Exception(f"Download failed: {response.status_code}")


if __name__ == "__main__":
    # Use the encrypted file from Phase 2
    encrypted_file = "../encryption/encrypted_files/test_document.txt.enc"
    meta_file = "../encryption/encrypted_files/test_document.txt.meta.json"

    # Check files exist
    if not os.path.exists(encrypted_file):
        print("Encrypted file not found!")
        print("Make sure you ran Phase 2 first (encryption/encrypt.py)")
        exit(1)

    # Upload to IPFS
    record = upload_encrypted_file(encrypted_file, meta_file)

    print("\n--- IPFS Upload Complete ---")
    print(f"File CID:  {record['file_cid']}")
    print(f"Meta CID:  {record['meta_cid']}")
    print(f"File URL:  {record['file_url']}")

    # Verify it's on IPFS
    verify_file_on_ipfs(record["file_cid"])

    print("\nPhase 3 Complete! File is on IPFS ✅")