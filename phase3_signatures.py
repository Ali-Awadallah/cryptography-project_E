"""
Phase 3: Digital Signature Module
Handles document signing and signature verification
"""
import os
import json
from datetime import datetime
from utils.crypto_utils import CryptoUtils
from user_management import UserManager
from config import DOCUMENTS_DIR
from utils.logger import get_logger
logger = get_logger(__name__)



class DigitalSignature:
    """Handles digital signature operations"""
    
    @staticmethod
    def sign_document(filepath, signer):
        """
        Sign a document with user's private key
        
        Args:
            filepath (str): Path to the document
            signer (User): User object with loaded private key
            
        Returns:
            dict: Signature information
        """
        # Read the document
        with open(filepath, 'rb') as f:
            document_data = f.read()
        
        # Compute SHA-256 hash
        document_hash = CryptoUtils.compute_hash(document_data)
        
        # Sign the hash
        signature = CryptoUtils.sign_data(document_hash, signer.private_key)
        
        # Create metadata
        metadata = {
            'signer_id': signer.user_id,
            'signer_name': signer.name,
            'document_hash': document_hash.hex(),
            'signature': signature.hex(),
            'timestamp': datetime.now().isoformat(),
            'algorithm': 'RSA-PSS with SHA-256'
        }
        
        # Save signature file
        filename = os.path.basename(filepath)
        signature_path = os.path.join(DOCUMENTS_DIR, f"{filename}.sig")
        
        with open(signature_path, 'w') as f:
            json.dump(metadata, f, indent=4)
        
        print(f"\n[Phase 3] Document signed successfully")
        print(f"  - Signer: {signer.name} ({signer.user_id})")
        print(f"  - Signature file: {signature_path}")
        print(f"  - Document hash: {document_hash.hex()[:32]}...")
        
        return {
            'signature_file': signature_path,
            'metadata': metadata
        }
    
    @staticmethod
    def verify_signature(filepath, signature_filepath):
        """
        Verify a document's signature
        
        Args:
            filepath (str): Path to the document
            signature_filepath (str): Path to the signature file
            
        Returns:
            dict: Verification result
        """
        # Load signature metadata
        with open(signature_filepath, 'r') as f:
            metadata = json.load(f)
        
        # Read the document
        with open(filepath, 'rb') as f:
            document_data = f.read()
        
        # Compute current hash
        current_hash = CryptoUtils.compute_hash(document_data)
        
        # Check if document has been modified
        stored_hash = bytes.fromhex(metadata['document_hash'])
        if current_hash != stored_hash:
            print("\n[Phase 3] ⚠️  VERIFICATION FAILED!")
            print("  - Reason: Document has been modified after signing")
            print(f"  - Expected hash: {stored_hash.hex()[:32]}...")
            print(f"  - Current hash:  {current_hash.hex()[:32]}...")
            
            return {
                'valid': False,
                'reason': 'Document modified',
                'signer_id': metadata['signer_id'],
                'timestamp': metadata['timestamp']
            }
        
        # Get signer's public key
        signer_public_key = UserManager.get_public_key(metadata['signer_id'])
        if not signer_public_key:
            print("\n[Phase 3] ⚠️  VERIFICATION FAILED!")
            print("  - Reason: Signer's public key not found")
            
            return {
                'valid': False,
                'reason': 'Public key not found',
                'signer_id': metadata['signer_id']
            }
        
        # Verify signature
        signature = bytes.fromhex(metadata['signature'])
        is_valid = CryptoUtils.verify_signature(current_hash, signature, signer_public_key)
        
        if is_valid:
            print("\n[Phase 3] ✓ SIGNATURE VERIFIED!")
            print(f"  - Signer: {metadata['signer_name']} ({metadata['signer_id']})")
            print(f"  - Signed on: {metadata['timestamp']}")
            print(f"  - Document hash: {current_hash.hex()[:32]}...")
            print("  - Document integrity: INTACT")
        else:
            print("\n[Phase 3] ⚠️  VERIFICATION FAILED!")
            print("  - Reason: Invalid signature")
        
        return {
            'valid': is_valid,
            'signer_id': metadata['signer_id'],
            'signer_name': metadata['signer_name'],
            'timestamp': metadata['timestamp'],
            'document_hash': current_hash.hex()
        }


class SignedDocumentPackage:
    """Creates and manages signed document packages"""
    
    @staticmethod
    def create_package(filepath, signer, recipient_id=None):
        """
        Create a complete signed document package
        
        Args:
            filepath (str): Path to the document
            signer (User): User object with loaded private key
            recipient_id (str): Optional recipient for encryption
            
        Returns:
            dict: Package information
        """
        # First, sign the document
        signature_info = DigitalSignature.sign_document(filepath, signer)
        
        package_info = {
            'original_file': filepath,
            'signature_file': signature_info['signature_file'],
            'signer_id': signer.user_id
        }
        
        # If recipient is specified, encrypt the document
        if recipient_id:
            from phase2_hybrid import HybridEncryption
            
            encrypted_info = HybridEncryption.encrypt_document(filepath, signer, recipient_id)
            package_info.update(encrypted_info)
            package_info['encrypted'] = True
            package_info['recipient_id'] = recipient_id
            
            print(f"\n[Phase 3] Complete package created (signed + encrypted)")
        else:
            package_info['encrypted'] = False
            print(f"\n[Phase 3] Complete package created (signed only)")
        
        return package_info
    
    @staticmethod
    def verify_package(filepath, signature_filepath, encrypted=False, 
                       key_filepath=None, recipient=None):
        """
        Verify and optionally decrypt a document package
        
        Args:
            filepath (str): Path to the document (or encrypted document)
            signature_filepath (str): Path to signature file
            encrypted (bool): Whether the document is encrypted
            key_filepath (str): Path to key file (if encrypted)
            recipient (User): Recipient user object (if encrypted)
            
        Returns:
            dict: Verification result
        """
        actual_filepath = filepath
        
        # If encrypted, decrypt first
        if encrypted:
            if not key_filepath or not recipient:
                raise ValueError("Key file and recipient required for encrypted documents")
            
            from phase2_hybrid import HybridEncryption
            actual_filepath = HybridEncryption.decrypt_document(
                filepath, key_filepath, recipient
            )
        
        # Verify signature
        verification_result = DigitalSignature.verify_signature(
            actual_filepath, signature_filepath
        )
        
        return verification_result
