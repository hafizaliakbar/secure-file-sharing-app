import hashlib
import os
from datetime import datetime

def calculate_hash(file_path, algorithm='sha512'):
    """Calculate hash of file using specified algorithm"""
    try:
        if algorithm.lower() == 'sha256':
            hash_obj = hashlib.sha256()
        elif algorithm.lower() == 'sha512':
            hash_obj = hashlib.sha512()
        else:
            raise ValueError(f"Unsupported hash algorithm: {algorithm}")
        
        with open(file_path, "rb") as f:
            # Read file in chunks to handle large files efficiently
            for chunk in iter(lambda: f.read(4096), b""):
                hash_obj.update(chunk)
        
        return hash_obj.hexdigest()
    except Exception as e:
        raise Exception(f"Failed to calculate hash: {str(e)}")

def verify_integrity(file_path, expected_hash, algorithm='sha512'):
    """Verify file integrity by comparing hashes"""
    try:
        if not os.path.exists(file_path):
            return False, "File does not exist"
        
        actual_hash = calculate_hash(file_path, algorithm)
        
        if actual_hash == expected_hash:
            return True, f"Integrity verified: File has not been modified. Hash: {actual_hash}"
        else:
            return False, f"Integrity check failed: File has been modified!\nExpected: {expected_hash}\nActual: {actual_hash}"
    
    except Exception as e:
        return False, f"Integrity verification failed: {str(e)}"

def create_integrity_report(file_path, algorithm='sha512'):
    """Create a detailed integrity report for a file"""
    try:
        if not os.path.exists(file_path):
            return None, "File does not exist"
        
        file_size = os.path.getsize(file_path)
        file_hash = calculate_hash(file_path, algorithm)
        modified_time = datetime.fromtimestamp(os.path.getmtime(file_path))
        
        report = {
            "file_path": file_path,
            "file_name": os.path.basename(file_path),
            "file_size": file_size,
            "file_size_mb": round(file_size / (1024 * 1024), 2),
            "hash_algorithm": algorithm.upper(),
            "file_hash": file_hash,
            "last_modified": modified_time.isoformat(),
            "verification_timestamp": datetime.now().isoformat()
        }
        
        return report, None
    
    except Exception as e:
        return None, f"Failed to create integrity report: {str(e)}"

def batch_verify_files(file_list, algorithm='sha512'):
    """Verify integrity of multiple files"""
    results = []
    
    for file_info in file_list:
        if isinstance(file_info, dict):
            file_path = file_info.get('file_path')
            expected_hash = file_info.get('expected_hash')
        else:
            file_path = file_info
            expected_hash = None
        
        if expected_hash:
            is_valid, message = verify_integrity(file_path, expected_hash, algorithm)
            results.append({
                "file_path": file_path,
                "is_valid": is_valid,
                "message": message,
                "expected_hash": expected_hash
            })
        else:
            # Just calculate hash if no expected hash provided
            try:
                actual_hash = calculate_hash(file_path, algorithm)
                results.append({
                    "file_path": file_path,
                    "is_valid": True,
                    "message": f"Hash calculated successfully: {actual_hash}",
                    "calculated_hash": actual_hash
                })
            except Exception as e:
                results.append({
                    "file_path": file_path,
                    "is_valid": False,
                    "message": f"Failed to calculate hash: {str(e)}",
                    "calculated_hash": None
                })
    
    return results
