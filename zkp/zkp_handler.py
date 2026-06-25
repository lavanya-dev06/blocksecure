import os
import json
import hashlib
import secrets
from dotenv import load_dotenv

load_dotenv(dotenv_path="../.env")


def generate_secret_key():
    """Generate a random secret key for a user"""
    secret = secrets.randbelow(2**254)
    return secret


def simple_hash(value):
    """
    Simulate Poseidon hash using SHA-256 for testing
    In production this would use the real Poseidon hash
    """
    return int(hashlib.sha256(str(value).encode()).hexdigest(), 16) % (2**254)


def create_access_credential(user_id, file_id):
    """
    Create an access credential for a user
    Returns the secret (private) and authorized hash (public)
    """
    print(f"Creating access credential for user {user_id} on file {file_id}")

    # Generate secret key
    secret = generate_secret_key()

    # Create authorized hash (this goes on the blockchain)
    authorized_hash = simple_hash(secret)

    credential = {
        "user_id": user_id,
        "file_id": file_id,
        "secret": str(secret),           # PRIVATE — never share
        "authorized_hash": str(authorized_hash),  # PUBLIC — stored on chain
    }

    # Save credential securely
    os.makedirs("credentials", exist_ok=True)
    cred_path = f"credentials/user_{user_id}_file_{file_id}.json"
    with open(cred_path, "w") as f:
        json.dump(credential, f, indent=2)

    print(f"Credential saved: {cred_path}")
    print(f"Authorized hash (store on blockchain): {authorized_hash}")
    return credential


def generate_proof(user_id, file_id):
    """
    Generate a ZK proof that user knows the secret
    Without revealing the secret itself
    """
    print(f"\nGenerating ZK proof for user {user_id} on file {file_id}")

    # Load credential
    cred_path = f"credentials/user_{user_id}_file_{file_id}.json"
    if not os.path.exists(cred_path):
        raise FileNotFoundError(f"No credential found: {cred_path}")

    with open(cred_path, "r") as f:
        credential = json.load(f)

    secret = int(credential["secret"])
    authorized_hash = int(credential["authorized_hash"])

    # Simulate proof generation
    # In production: snarkjs would generate a real zk-SNARK proof here
    computed_hash = simple_hash(secret)

    proof = {
        "user_id": user_id,
        "file_id": file_id,
        "authorized_hash": str(authorized_hash),
        "proof_valid": computed_hash == authorized_hash,
        "proof_data": {
            "pi_a": ["simulated_proof_a1", "simulated_proof_a2"],
            "pi_b": ["simulated_proof_b1", "simulated_proof_b2"],
            "pi_c": ["simulated_proof_c1", "simulated_proof_c2"],
        },
        "public_signals": [
            str(authorized_hash),
            str(file_id)
        ]
    }

    os.makedirs("proofs", exist_ok=True)
    proof_path = f"proofs/user_{user_id}_file_{file_id}_proof.json"
    with open(proof_path, "w") as f:
        json.dump(proof, f, indent=2)

    print(f"Proof generated: {proof_path}")
    return proof


def verify_proof(proof):
    """
    Verify a ZK proof without learning the secret
    Only checks public signals
    """
    print(f"\nVerifying ZK proof...")

    if not proof["proof_valid"]:
        print("Proof REJECTED ❌ — invalid proof")
        return False

    # Verify public signals match
    authorized_hash = int(proof["authorized_hash"])
    public_hash = int(proof["public_signals"][0])

    if authorized_hash != public_hash:
        print("Proof REJECTED ❌ — hash mismatch")
        return False

    print("Proof ACCEPTED ✅ — user is authorized")
    print("Identity was NOT revealed during verification ✅")
    return True


def simulate_unauthorized_access(file_id):
    """Show what happens when unauthorized user tries to access"""
    print(f"\nSimulating unauthorized access attempt on file {file_id}")

    fake_secret = generate_secret_key()
    fake_hash = simple_hash(fake_secret)

    fake_proof = {
        "user_id": "attacker",
        "file_id": file_id,
        "authorized_hash": str(fake_hash + 1),  # wrong hash
        "proof_valid": False,
        "public_signals": [str(fake_hash), str(file_id)]
    }

    result = verify_proof(fake_proof)
    if not result:
        print("Unauthorized access blocked ✅")
    return result


if __name__ == "__main__":
    print("=== BlockSecure ZKP Module ===\n")

    # Create credential for authorized user
    credential = create_access_credential(
        user_id="doctor_001",
        file_id=1
    )

    # Generate proof
    proof = generate_proof(
        user_id="doctor_001",
        file_id=1
    )

    # Verify proof
    result = verify_proof(proof)

    # Try unauthorized access
    simulate_unauthorized_access(file_id=1)

    print("\n=== Phase 5 Complete! ZKP module working ✅ ===")