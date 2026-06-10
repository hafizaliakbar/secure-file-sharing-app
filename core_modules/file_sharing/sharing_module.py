import os
import shutil
import json
import zipfile
from datetime import datetime
from core_modules.integrity_verification.integrity_module import calculate_hash
from core_modules.encryption_decryption.encrypt_module import get_user_public_key, verify_signature

def create_secure_package(encrypted_file_path, receiver_username, sender_username, signature=None, output_dir="packages"):
    """Create a secure package for file sharing with digital signature support"""
    try:
        os.makedirs(output_dir, exist_ok=True)
        
        # Get file info
        filename = os.path.basename(encrypted_file_path)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        package_name = f"{sender_username}_to_{receiver_username}_{timestamp}"
        package_path = os.path.join(output_dir, package_name)
        
        # Create package directory
        os.makedirs(package_path, exist_ok=True)
        
        # Copy encrypted file
        encrypted_filename = f"{filename}"
        encrypted_dest = os.path.join(package_path, encrypted_filename)
        shutil.copy2(encrypted_file_path, encrypted_dest)
        
        # Calculate file hash for integrity verification
        file_hash = calculate_hash(encrypted_dest, 'sha512')
        
        # Create package metadata
        metadata = {
            "package_info": {
                "sender": sender_username,
                "receiver": receiver_username,
                "created_at": datetime.now().isoformat(),
                "package_name": package_name,
                "encrypted_filename": encrypted_filename
            },
            "file_info": {
                "original_filename": filename.replace('.enc', ''),
                "encrypted_filename": encrypted_filename,
                "file_hash": file_hash,
                "hash_algorithm": "SHA-512",
                "file_size": os.path.getsize(encrypted_dest)
            },
            "security_info": {
                "encryption_algorithm": "AES-256-GCM + RSA-2048",
                "integrity_check": "SHA-512",
                "digital_signature": "RSA-2048 + SHA-512",
                "requires_private_key": True
            },
            "digital_signature": {
                "algorithm": "SHA-512 + RSA-2048",
                "signature": signature
            },
            "instructions": {
                "step_1": "Import this package using the 'Import Package' feature",
                "step_2": "Ensure you have the corresponding private key",
                "step_3": "Use the 'Decrypt File' feature to decrypt the file",
                "step_4": "Verify file integrity and authenticity using the provided hash and signature"
            }
        }
        
        # Save metadata
        metadata_path = os.path.join(package_path, "package_metadata.json")
        with open(metadata_path, "w") as f:
            json.dump(metadata, f, indent=2)
        
        # Create README file
        readme_content = f"""Secure File Package
==================

This package contains an encrypted file from {sender_username} to {receiver_username}.

Package Contents:
- {encrypted_filename}: The encrypted file
- package_metadata.json: Package information and instructions
- README.txt: This file

Instructions:
1. Import this package using the Secure File Sharing application
2. Use your private key to decrypt the file
3. Verify file integrity using the provided hash
4. Verify sender authenticity using the digital signature

Security Features:
- AES-256-GCM encryption for file content
- RSA-2048 for secure key exchange
- SHA-512 for integrity verification
- RSA-2048 + SHA-512 digital signatures for sender authenticity

Created: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""
        
        readme_path = os.path.join(package_path, "README.txt")
        with open(readme_path, "w") as f:
            f.write(readme_content)
        
        # Create ZIP package for easy transfer
        zip_path = f"{package_path}.zip"
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(package_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, package_path)
                    zipf.write(file_path, arcname)
        
        return True, {
            "package_path": package_path,
            "zip_path": zip_path,
            "package_name": package_name,
            "metadata": metadata
        }
        
    except Exception as e:
        return False, f"Failed to create package: {str(e)}"


def import_package(package_path, destination_folder="files"):
    """Import a secure package and verify digital signature"""
    try:
        os.makedirs(destination_folder, exist_ok=True)
        
        # Check if it's a ZIP file
        if package_path.endswith('.zip'):
            # Extract ZIP file
            extract_dir = package_path.replace('.zip', '_extracted')
            with zipfile.ZipFile(package_path, 'r') as zipf:
                zipf.extractall(extract_dir)
            package_dir = extract_dir
        else:
            package_dir = package_path
        
        # Find encrypted file and metadata
        encrypted_file = None
        metadata_file = None
        
        for file in os.listdir(package_dir):
            if file.endswith('.enc'):
                encrypted_file = os.path.join(package_dir, file)
            elif file == 'package_metadata.json':
                metadata_file = os.path.join(package_dir, file)
        
        if not encrypted_file:
            return False, "No encrypted file found in package"
        
        # Copy encrypted file to destination
        filename = os.path.basename(encrypted_file)
        dest_path = os.path.join(destination_folder, filename)
        shutil.copy2(encrypted_file, dest_path)
        
        # Load metadata if available
        metadata = None
        signature_verified = None
        
        if metadata_file and os.path.exists(metadata_file):
            with open(metadata_file, 'r') as f:
                metadata = json.load(f)
            
            # Verify digital signature
            signature = metadata.get("digital_signature", {}).get("signature")
            sender = metadata.get("package_info", {}).get("sender")
            
            if signature and sender:
                sender_public_key_path = get_user_public_key(sender)
                if sender_public_key_path:
                    signature_verified = verify_signature(encrypted_file, signature, sender_public_key_path)
        
        # Clean up extracted files if it was a ZIP
        if package_path.endswith('.zip') and os.path.exists(extract_dir):
            shutil.rmtree(extract_dir)
        
        return True, {
            "imported_file": dest_path,
            "filename": filename,
            "metadata": metadata,
            "signature_verified": signature_verified
        }
        
    except Exception as e:
        return False, f"Failed to import package: {str(e)}"


def list_available_packages(packages_dir="packages"):
    """List all available packages - SHOWS ALL"""
    try:
        if not os.path.exists(packages_dir):
            return []
        
        packages = []
        for item in os.listdir(packages_dir):
            item_path = os.path.join(packages_dir, item)
            
            if os.path.isdir(item_path):
                # Include ALL directories (old & new packages)
                packages.append({
                    "name": item,
                    "path": item_path,
                    "type": "directory"
                })
            
            elif item.endswith('.zip'):
                # Include ALL ZIP files
                packages.append({
                    "name": item,
                    "path": item_path,
                    "type": "zip"
                })
        
        return packages
        
    except Exception as e:
        return []


def get_package_info(package_path):
    """Get detailed information about a package"""
    try:
        if package_path.endswith('.zip'):
            # Extract metadata from ZIP
            with zipfile.ZipFile(package_path, 'r') as zipf:
                if 'package_metadata.json' in zipf.namelist():
                    metadata_content = zipf.read('package_metadata.json')
                    metadata = json.loads(metadata_content.decode())
                    return True, metadata
        else:
            # Read from directory
            metadata_file = os.path.join(package_path, "package_metadata.json")
            if os.path.exists(metadata_file):
                with open(metadata_file, 'r') as f:
                    metadata = json.load(f)
                return True, metadata
        
        return False, "No metadata found in package"
        
    except Exception as e:
        return False, f"Failed to read package info: {str(e)}"
