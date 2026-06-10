from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Random import get_random_bytes
from Crypto.Signature import pkcs1_15
from Crypto.Hash import SHA512
import os
import json
import hashlib
import base64
from datetime import datetime


def sign_file(file_path, private_key_path):
    """Sign the file (SHA-512 hash) with the sender's private key"""
    with open(file_path, "rb") as f:
        data = f.read()
    key = RSA.import_key(open(private_key_path).read())
    h = SHA512.new(data)
    signature = pkcs1_15.new(key).sign(h)
    return signature.hex()


def verify_signature(file_path, signature_hex, public_key_path):
    """Verify the file against a SHA-512 signature using sender's public key"""
    with open(file_path, "rb") as f:
        data = f.read()
    key = RSA.import_key(open(public_key_path).read())
    h = SHA512.new(data)
    signature = bytes.fromhex(signature_hex)
    try:
        pkcs1_15.new(key).verify(h, signature)
        return True
    except (ValueError, TypeError):
        return False


def generate_rsa_keys(username):
    """Generate RSA key pair for user"""
    try:
        key = RSA.generate(2048)
        private_key = key.export_key()
        public_key = key.publickey().export_key()

        os.makedirs("keys", exist_ok=True)
        
        private_key_path = f"keys/{username}_private.pem"
        with open(private_key_path, "wb") as f:
            f.write(private_key)
        
        public_key_path = f"keys/{username}_public.pem"
        with open(public_key_path, "wb") as f:
            f.write(public_key)
        
        key_metadata = {
            "username": username,
            "created_at": datetime.now().isoformat(),
            "key_size": 2048,
            "algorithm": "RSA"
        }
        
        with open(f"keys/{username}_metadata.json", "w") as f:
            json.dump(key_metadata, f, indent=2)
        
        return True, f"RSA keys generated successfully for {username}"
    except Exception as e:
        return False, f"Failed to generate keys: {str(e)}"


def get_user_public_key(username):
    """Get user's public key"""
    public_key_path = f"keys/{username}_public.pem"
    if os.path.exists(public_key_path):
        return public_key_path
    return None


def get_user_private_key(username):
    """Get user's private key"""
    private_key_path = f"keys/{username}_private.pem"
    if os.path.exists(private_key_path):
        return private_key_path
    return None


def encrypt_file(file_path, receiver_username, sender_username):
    """Encrypt file using AES-256-GCM and generate KEY FILE for easy sharing"""
    try:
        # Check if receiver's public key exists
        receiver_public_key_path = get_user_public_key(receiver_username)
        if not receiver_public_key_path:
            return False, f"Public key not found for user: {receiver_username}"
        
        # Read file data
        with open(file_path, "rb") as f:
            data = f.read()
        
        # Generate AES-256 session key
        session_key = get_random_bytes(32)  # 256 bits

        # Prepare base filename
        base_filename = os.path.basename(file_path)

        # Encrypt data with AES-256-GCM
        cipher_aes = AES.new(session_key, AES.MODE_GCM)
        ciphertext, tag = cipher_aes.encrypt_and_digest(data)
        
        # Encrypt session key with RSA (for backward compatibility)
        recipient_key = RSA.import_key(open(receiver_public_key_path).read())
        cipher_rsa = PKCS1_OAEP.new(recipient_key)
        enc_session_key = cipher_rsa.encrypt(session_key)
        
        # Create encrypted file in receiver's INBOX
        encrypted_filename = f"{base_filename}.enc"
        inbox_folder = os.path.join("inbox", receiver_username)
        os.makedirs(inbox_folder, exist_ok=True)
        encrypted_path = os.path.join(inbox_folder, encrypted_filename)

        
        with open(encrypted_path, "wb") as f_out:
            # Write metadata header
            metadata = {
                "sender": sender_username,
                "receiver": receiver_username,
                "original_filename": base_filename,
                "encrypted_at": datetime.now().isoformat(),
                "algorithm": "AES-256-GCM + RSA-2048"
            }
            
            metadata_json = json.dumps(metadata).encode()
            metadata_length = len(metadata_json).to_bytes(4, 'big')
            f_out.write(metadata_length)
            f_out.write(metadata_json)
            
            # Write encrypted data
            f_out.write(enc_session_key)
            f_out.write(cipher_aes.nonce)
            f_out.write(tag)
            f_out.write(ciphertext)
        
        # Calculate file hash
        file_hash = hashlib.sha512(data).hexdigest()
        
        # Digital signature
        sender_private_key_path = get_user_private_key(sender_username)
        signature = sign_file(encrypted_path, sender_private_key_path)
        
        return True, {
        "encrypted_path": encrypted_path,
        "encrypted_filename": encrypted_filename,
        "file_hash": file_hash,
        "original_filename": base_filename,
        "signature": signature
        }

        
    except Exception as e:
        return False, f"Encryption failed: {str(e)}"


def decrypt_file(encrypted_path, username, key_file_path=None, output_filename=None):
    """Decrypt file using receiver's RSA private key (no external key file)."""
    try:
        os.makedirs("files", exist_ok=True)

        # Use RSA private key (intended receiver only)
        private_key_path = get_user_private_key(username)
        if not private_key_path:
            return False, f"Private key not found for user: {username}"

        with open(encrypted_path, "rb") as f:
            # Read metadata
            metadata_length = int.from_bytes(f.read(4), 'big')
            metadata_json = f.read(metadata_length)
            metadata = json.loads(metadata_json.decode())

            # Ensure this file is intended for this user
            if metadata.get("receiver") != username:
                return False, "This encrypted file is not intended for you"

            private_key = RSA.import_key(open(private_key_path).read())
            enc_session_key = f.read(private_key.size_in_bytes())
            nonce = f.read(16)
            tag = f.read(16)
            ciphertext = f.read()

        # Decrypt AES session key with RSA
        cipher_rsa = PKCS1_OAEP.new(private_key)
        session_key = cipher_rsa.decrypt(enc_session_key)

        # Decrypt file data with AES-GCM
        cipher_aes = AES.new(session_key, AES.MODE_GCM, nonce)
        data = cipher_aes.decrypt_and_verify(ciphertext, tag)

        # Determine output filename
        if not output_filename:
            output_filename = metadata.get("original_filename", "decrypted_file")

        output_path = os.path.join("files", output_filename)

        # Save decrypted file
        with open(output_path, "wb") as out:
            out.write(data)

        file_hash = hashlib.sha512(data).hexdigest()

        return True, {
            "output_path": output_path,
            "output_filename": output_filename,
            "file_hash": file_hash,
            "metadata": metadata
        }

    except Exception as e:
        return False, f"Decryption failed: {str(e)}"


def verify_file_integrity(file_path, expected_hash):
    """Verify file integrity using SHA-512"""
    try:
        with open(file_path, "rb") as f:
            data = f.read()
        actual_hash = hashlib.sha512(data).hexdigest()
        return actual_hash == expected_hash, actual_hash
    except Exception as e:
        return False, f"Integrity check failed: {str(e)}"
