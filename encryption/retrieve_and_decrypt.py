import os
import json
import requests
from dotenv import load_dotenv

load_dotenv(dotenv_path="../.env")

IPFS_GATEWAY = "https://gateway.pinata.cloud/ipfs/"


def retrieve_and_decrypt(file_cid, meta_cid, output_name):
    """
    Download encrypted file from IPFS and decrypt it
    """
    print(f"Retrieving file from IPFS...")

    # Step 1 - Download encrypted file from IPFS
    enc_url = f"{IPFS_GATEWAY}{file_cid}"
    print(f"Downloading from: {enc_url}")
    enc_response = requests.get(enc_url, timeout=30)

    if enc_response.status_code != 200:
        raise Exception(f"Failed to download file: {enc_response.status_code}")

    # Save encrypted file temporarily
    os.makedirs("temp", exist_ok=True)
    enc_path = f"temp/{output_name}.enc"
    with open(enc_path, "wb") as f:
        f.write(enc_response.content)
    print(f"Encrypted file downloaded ✅")

    # Step 2 - Download metadata from IPFS
    meta_url = f"{IPFS_GATEWAY}{meta_cid}"
    print(f"Downloading metadata from: {meta_url}")
    meta_response = requests.get(meta_url, timeout=30)

    if meta_response.status_code != 200:
        raise Exception(f"Failed to download metadata: {meta_response.status_code}")

    meta_path = f"temp/{output_name}.meta.json"
    with open(meta_path, "w") as f:
        f.write(meta_response.text)
    print(f"Metadata downloaded ✅")

    # Step 3 - Decrypt the file
    print(f"Decrypting file...")
    from encrypt import decrypt_file
    output_path = decrypt_file(enc_path, meta_path)

    print(f"\nFile successfully retrieved and decrypted!")
    print(f"Saved to: {output_path}")
    return output_path


if __name__ == "__main__":
    # Load your IPFS record
    record_path = "../ipfs/ipfs_records/test_document.txt_ipfs_record.json"

    if not os.path.exists(record_path):
        print("No IPFS record found!")
        print("Make sure you ran Phase 3 first.")
        exit(1)

    with open(record_path, "r") as f:
        record = json.load(f)

    print("=== BlockSecure File Retrieval ===\n")
    print(f"File CID:  {record['file_cid']}")
    print(f"Meta CID:  {record['meta_cid']}")
    print()

    # Retrieve and decrypt
    output = retrieve_and_decrypt(
        file_cid=record["file_cid"],
        meta_cid=record["meta_cid"],
        output_name="test_document.txt"
    )

    # Show contents
    if output.endswith(".txt"):
        with open(output, "r") as f:
            print(f"\nFile contents: {f.read()}")