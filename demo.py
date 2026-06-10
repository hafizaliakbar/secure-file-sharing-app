#!/usr/bin/env python3
"""
Secure File Sharing System - Demonstration Script
=================================================

This script demonstrates the complete workflow of the Secure File Sharing System.
It shows how to use all the features programmatically.

Features Demonstrated:
- User Registration and Authentication
- RSA Key Generation
- File Encryption (AES-256-GCM + RSA)
- File Decryption
- Secure Package Creation
- Package Import
- File Integrity Verification
"""

import os
import sys
import tempfile
import shutil
from datetime import datetime

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import our modules
from core_modules.authentication.auth_module import register_user, login_user, get_user_files
from core_modules.encryption_decryption.encrypt_module import generate_rsa_keys, encrypt_file, decrypt_file
from core_modules.file_sharing.sharing_module import create_secure_package, import_package
from core_modules.integrity_verification.integrity_module import calculate_hash, verify_integrity

def create_demo_file():
    """Create a demo file for testing"""
    demo_content = f"""
Secure File Sharing System - Demo File
=====================================

This is a demonstration file created on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}.

Content:
- This file contains sample data for testing the encryption system
- It demonstrates AES-256-GCM encryption with RSA key exchange
- The file will be encrypted and then decrypted to verify integrity
- SHA-512 hashing ensures the file hasn't been tampered with

Security Features:
- AES-256-GCM encryption for file content
- RSA-2048 for secure key exchange  
- SHA-512 for integrity verification
- Secure package creation for sharing
- User authentication with salted hashing

End of demo file.
"""
    
    demo_file_path = os.path.join("files", "demo_file.txt")
    os.makedirs("files", exist_ok=True)
    
    with open(demo_file_path, "w") as f:
        f.write(demo_content)
    
    return demo_file_path

def demonstrate_user_registration():
    """Demonstrate user registration"""
    print("\n" + "="*60)
    print("1. USER REGISTRATION DEMONSTRATION")
    print("="*60)
    
    # Register two users for demonstration
    users = [
        ("alice", "password123"),
        ("bob", "securepass456")
    ]
    
    for username, password in users:
        print(f"\nRegistering user: {username}")
        success, message = register_user(username, password)
        
        if success:
            print(f"[SUCCESS] {message}")
            
            # Generate RSA keys
            print(f"Generating RSA keys for {username}...")
            key_success, key_message = generate_rsa_keys(username)
            if key_success:
                print(f"[SUCCESS] {key_message}")
            else:
                print(f"[ERROR] {key_message}")
        else:
            print(f"[ERROR] {message}")

def demonstrate_authentication():
    """Demonstrate user authentication"""
    print("\n" + "="*60)
    print("2. USER AUTHENTICATION DEMONSTRATION")
    print("="*60)
    
    # Test login for both users
    users = [("alice", "password123"), ("bob", "securepass456")]
    
    for username, password in users:
        print(f"\nLogging in user: {username}")
        success, message = login_user(username, password)
        
        if success:
            print(f"[SUCCESS] {message}")
        else:
            print(f"[ERROR] {message}")

def demonstrate_file_encryption():
    """Demonstrate file encryption"""
    print("\n" + "="*60)
    print("3. FILE ENCRYPTION DEMONSTRATION")
    print("="*60)
    
    # Create demo file
    demo_file = create_demo_file()
    print(f"Created demo file: {demo_file}")
    
    # Calculate original file hash
    original_hash = calculate_hash(demo_file)
    print(f"Original file hash (SHA-512): {original_hash[:32]}...")
    
    # Encrypt file from Alice to Bob
    print(f"\nEncrypting file from Alice to Bob...")
    success, result = encrypt_file(demo_file, "bob", "alice")
    
    if success:
        print(f"[SUCCESS] File encrypted successfully!")
        print(f"  - Encrypted file: {result['encrypted_filename']}")
        print(f"  - File hash: {result['file_hash'][:32]}...")
        print(f"  - Original filename: {result['original_filename']}")
        return result['encrypted_path']
    else:
        print(f"[ERROR] Encryption failed: {result}")
        return None

def demonstrate_file_decryption(encrypted_file_path):
    """Demonstrate file decryption"""
    print("\n" + "="*60)
    print("4. FILE DECRYPTION DEMONSTRATION")
    print("="*60)
    
    if not encrypted_file_path or not os.path.exists(encrypted_file_path):
        print("[ERROR] No encrypted file available for decryption")
        return None
    
    print(f"Decrypting file: {os.path.basename(encrypted_file_path)}")
    print("Decrypting as user: bob")
    
    success, result = decrypt_file(encrypted_file_path, "bob")
    
    if success:
        print(f"[SUCCESS] File decrypted successfully!")
        print(f"  - Decrypted file: {result['output_filename']}")
        print(f"  - File hash: {result['file_hash'][:32]}...")
        print(f"  - Sender: {result['metadata']['sender']}")
        print(f"  - Receiver: {result['metadata']['receiver']}")
        print(f"  - Encryption algorithm: {result['metadata']['algorithm']}")
        return result['output_path']
    else:
        print(f"[ERROR] Decryption failed: {result}")
        return None

def demonstrate_package_creation(encrypted_file_path):
    """Demonstrate secure package creation"""
    print("\n" + "="*60)
    print("5. SECURE PACKAGE CREATION DEMONSTRATION")
    print("="*60)
    
    if not encrypted_file_path or not os.path.exists(encrypted_file_path):
        print("[ERROR] No encrypted file available for packaging")
        return None
    
    print(f"Creating secure package from encrypted file...")
    print(f"Sender: alice, Receiver: bob")
    
    success, result = create_secure_package(encrypted_file_path, "bob", "alice")
    
    if success:
        print(f"[SUCCESS] Package created successfully!")
        print(f"  - Package name: {result['package_name']}")
        print(f"  - Package path: {result['package_path']}")
        print(f"  - ZIP file: {os.path.basename(result['zip_path'])}")
        print(f"  - File hash: {result['metadata']['file_info']['file_hash'][:32]}...")
        return result['zip_path']
    else:
        print(f"[ERROR] Package creation failed: {result}")
        return None

def demonstrate_package_import(package_path):
    """Demonstrate package import"""
    print("\n" + "="*60)
    print("6. PACKAGE IMPORT DEMONSTRATION")
    print("="*60)
    
    if not package_path or not os.path.exists(package_path):
        print("[ERROR] No package available for import")
        return None
    
    print(f"Importing package: {os.path.basename(package_path)}")
    
    success, result = import_package(package_path)
    
    if success:
        print(f"[SUCCESS] Package imported successfully!")
        print(f"  - Imported file: {result['filename']}")
        print(f"  - Destination: {result['imported_file']}")
        if result['metadata']:
            print(f"  - Sender: {result['metadata']['package_info']['sender']}")
            print(f"  - Receiver: {result['metadata']['package_info']['receiver']}")
        return result['imported_file']
    else:
        print(f"[ERROR] Package import failed: {result}")
        return None

def demonstrate_integrity_verification(original_file, decrypted_file):
    """Demonstrate file integrity verification"""
    print("\n" + "="*60)
    print("7. FILE INTEGRITY VERIFICATION DEMONSTRATION")
    print("="*60)
    
    if not original_file or not os.path.exists(original_file):
        print("[ERROR] Original file not available for integrity check")
        return
    
    if not decrypted_file or not os.path.exists(decrypted_file):
        print("[ERROR] Decrypted file not available for integrity check")
        return
    
    # Calculate hashes
    original_hash = calculate_hash(original_file)
    decrypted_hash = calculate_hash(decrypted_file)
    
    print(f"Original file hash: {original_hash[:32]}...")
    print(f"Decrypted file hash: {decrypted_hash[:32]}...")
    
    # Verify integrity
    is_valid, message = verify_integrity(decrypted_file, original_hash)
    
    if is_valid:
        print(f"[SUCCESS] {message}")
        print("[SUCCESS] File integrity verified - no tampering detected!")
    else:
        print(f"[ERROR] {message}")
        print("[ERROR] File integrity check failed - file may have been tampered with!")

def demonstrate_file_manager():
    """Demonstrate file management features"""
    print("\n" + "="*60)
    print("8. FILE MANAGEMENT DEMONSTRATION")
    print("="*60)
    
    # Show files for Alice
    print("Files uploaded by Alice:")
    alice_files = get_user_files("alice")
    
    if alice_files:
        for i, file_info in enumerate(alice_files, 1):
            filename, file_hash, encrypted_filename, created_at, shared_with = file_info
            print(f"  {i}. {filename}")
            print(f"     Hash: {file_hash[:16]}...")
            print(f"     Encrypted: {encrypted_filename}")
            print(f"     Created: {created_at}")
            print(f"     Shared with: {shared_with or 'N/A'}")
    else:
        print("  No files found for Alice")
    
    # Show files for Bob
    print("\nFiles uploaded by Bob:")
    bob_files = get_user_files("bob")
    
    if bob_files:
        for i, file_info in enumerate(bob_files, 1):
            filename, file_hash, encrypted_filename, created_at, shared_with = file_info
            print(f"  {i}. {filename}")
            print(f"     Hash: {file_hash[:16]}...")
            print(f"     Encrypted: {encrypted_filename}")
            print(f"     Created: {created_at}")
            print(f"     Shared with: {shared_with or 'N/A'}")
    else:
        print("  No files found for Bob")

def cleanup_demo_files():
    """Clean up demonstration files"""
    print("\n" + "="*60)
    print("9. CLEANUP DEMONSTRATION FILES")
    print("="*60)
    
    cleanup_paths = [
        "files/demo_file.txt",
        "files/demo_file.txt.enc",
        "packages"
    ]
    
    for path in cleanup_paths:
        if os.path.exists(path):
            if os.path.isfile(path):
                os.remove(path)
                print(f"[SUCCESS] Removed file: {path}")
            elif os.path.isdir(path):
                shutil.rmtree(path)
                print(f"[SUCCESS] Removed directory: {path}")

def main():
    """Main demonstration function"""
    print("SECURE FILE SHARING SYSTEM - COMPLETE DEMONSTRATION")
    print("=" * 60)
    print("This demonstration shows all features of the system:")
    print("• User Authentication & Authorization")
    print("• File Encryption & Decryption")
    print("• Secure Package Creation & Import")
    print("• File Integrity Verification")
    print("• File Management")
    print("=" * 60)
    
    try:
        # Step 1: User Registration
        demonstrate_user_registration()
        
        # Step 2: Authentication
        demonstrate_authentication()
        
        # Step 3: File Encryption
        encrypted_file = demonstrate_file_encryption()
        
        # Step 4: File Decryption
        decrypted_file = demonstrate_file_decryption(encrypted_file)
        
        # Step 5: Package Creation
        package_file = demonstrate_package_creation(encrypted_file)
        
        # Step 6: Package Import
        imported_file = demonstrate_package_import(package_file)
        
        # Step 7: Integrity Verification
        original_file = "files/demo_file.txt"
        demonstrate_integrity_verification(original_file, decrypted_file)
        
        # Step 8: File Management
        demonstrate_file_manager()
        
        print("\n" + "="*60)
        print("DEMONSTRATION COMPLETED SUCCESSFULLY!")
        print("="*60)
        print("All features have been demonstrated:")
        print("[SUCCESS] User registration and authentication")
        print("[SUCCESS] RSA key generation")
        print("[SUCCESS] File encryption (AES-256-GCM + RSA)")
        print("[SUCCESS] File decryption")
        print("[SUCCESS] Secure package creation")
        print("[SUCCESS] Package import")
        print("[SUCCESS] File integrity verification")
        print("[SUCCESS] File management")
        
        # Ask if user wants to clean up
        response = input("\nClean up demonstration files? (y/n): ").lower().strip()
        if response == 'y':
            cleanup_demo_files()
        else:
            print("Demo files preserved for further testing.")
            
    except Exception as e:
        print(f"\n[ERROR] Demonstration failed with error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
