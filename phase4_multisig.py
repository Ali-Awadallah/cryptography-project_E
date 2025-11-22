"""
Phase 4: Multi-Signature Workflow Module
Handles sequential signing by multiple users
"""
import os
import json
from datetime import datetime
from utils.crypto_utils import CryptoUtils
from user_management import UserManager
from config import DOCUMENTS_DIR


class MultiSignature:
    """Handles multi-signature workflow"""
    
    @staticmethod
    def create_multisig_document(filepath, required_signers):
        """
        Initialize a document for multi-signature workflow
        
        Args:
            filepath (str): Path to the document
            required_signers (list): List of user IDs who must sign
            
        Returns:
            str: Path to multisig metadata file
        """
        # Read and hash the original document
        with open(filepath, 'rb') as f:
            document_data = f.read()
        
        document_hash = CryptoUtils.compute_hash(document_data)
        
        # Create multisig metadata
        filename = os.path.basename(filepath)
        metadata = {
            'original_filename': filename,
            'document_hash': document_hash.hex(),
            'required_signers': required_signers,
            'signatures': [],
            'created_at': datetime.now().isoformat(),
            'completed': False
        }
        
        # Save metadata
        multisig_path = os.path.join(DOCUMENTS_DIR, f"{filename}.multisig")
        with open(multisig_path, 'w') as f:
            json.dump(metadata, f, indent=4)
        
        print(f"\n[Phase 4] Multi-signature document initialized")
        print(f"  - Document: {filename}")
        print(f"  - Required signers: {', '.join(required_signers)}")
        print(f"  - Metadata file: {multisig_path}")
        
        return multisig_path
    
    @staticmethod
    def add_signature(filepath, multisig_filepath, signer):
        """
        Add a signature to the multi-signature chain
        
        Args:
            filepath (str): Path to the original document
            multisig_filepath (str): Path to multisig metadata file
            signer (User): User object with loaded private key
            
        Returns:
            dict: Updated signature information
        """
        # Load multisig metadata
        with open(multisig_filepath, 'r') as f:
            metadata = json.load(f)
        
        # Check if this signer is required
        if signer.user_id not in metadata['required_signers']:
            raise ValueError(f"{signer.user_id} is not in the required signers list")
        
        # Check if already signed
        existing_signers = [sig['signer_id'] for sig in metadata['signatures']]
        if signer.user_id in existing_signers:
            raise ValueError(f"{signer.user_id} has already signed this document")
        
        # Verify document hasn't been modified
        with open(filepath, 'rb') as f:
            document_data = f.read()
        
        current_hash = CryptoUtils.compute_hash(document_data)
        original_hash = bytes.fromhex(metadata['document_hash'])
        
        if current_hash != original_hash:
            raise ValueError("Document has been modified! Cannot add signature.")
        
        # Create signature
        signature = CryptoUtils.sign_data(current_hash, signer.private_key)
        
        # Add signature to chain
        signature_entry = {
            'signer_id': signer.user_id,
            'signer_name': signer.name,
            'signature': signature.hex(),
            'timestamp': datetime.now().isoformat(),
            'signature_order': len(metadata['signatures']) + 1
        }
        
        metadata['signatures'].append(signature_entry)
        
        # Check if all signatures collected
        if len(metadata['signatures']) == len(metadata['required_signers']):
            metadata['completed'] = True
            metadata['completed_at'] = datetime.now().isoformat()
        
        # Save updated metadata
        with open(multisig_filepath, 'w') as f:
            json.dump(metadata, f, indent=4)
        
        print(f"\n[Phase 4] Signature added to chain")
        print(f"  - Signer: {signer.name} ({signer.user_id})")
        print(f"  - Signature order: {signature_entry['signature_order']}")
        print(f"  - Signatures collected: {len(metadata['signatures'])}/{len(metadata['required_signers'])}")
        
        if metadata['completed']:
            print("  - ✓ All required signatures collected!")
        
        return {
            'signatures_count': len(metadata['signatures']),
            'required_count': len(metadata['required_signers']),
            'completed': metadata['completed']
        }
    
    @staticmethod
    def verify_multisig(filepath, multisig_filepath):
        """
        Verify all signatures in the multi-signature chain
        
        Args:
            filepath (str): Path to the document
            multisig_filepath (str): Path to multisig metadata file
            
        Returns:
            dict: Verification results for all signatures
        """
        # Load multisig metadata
        with open(multisig_filepath, 'r') as f:
            metadata = json.load(f)
        
        # Read and hash the document
        with open(filepath, 'rb') as f:
            document_data = f.read()
        
        current_hash = CryptoUtils.compute_hash(document_data)
        original_hash = bytes.fromhex(metadata['document_hash'])
        
        print(f"\n[Phase 4] Verifying multi-signature document...")
        print(f"  - Document: {metadata['original_filename']}")
        print(f"  - Required signers: {len(metadata['required_signers'])}")
        print(f"  - Signatures found: {len(metadata['signatures'])}")
        
        # Check document integrity
        if current_hash != original_hash:
            print("\n⚠️  VERIFICATION FAILED!")
            print("  - Reason: Document has been modified after signing")
            return {
                'valid': False,
                'reason': 'Document modified',
                'signature_results': []
            }
        
        # Verify each signature
        signature_results = []
        all_valid = True
        
        print("\nVerifying individual signatures:")
        for sig in metadata['signatures']:
            signer_id = sig['signer_id']
            signer_name = sig['signer_name']
            
            # Get signer's public key
            public_key = UserManager.get_public_key(signer_id)
            
            if not public_key:
                print(f"  [{sig['signature_order']}] ✗ {signer_name} - Public key not found")
                all_valid = False
                signature_results.append({
                    'signer_id': signer_id,
                    'signer_name': signer_name,
                    'valid': False,
                    'reason': 'Public key not found'
                })
                continue
            
            # Verify signature
            signature = bytes.fromhex(sig['signature'])
            is_valid = CryptoUtils.verify_signature(current_hash, signature, public_key)
            
            status = "✓" if is_valid else "✗"
            print(f"  [{sig['signature_order']}] {status} {signer_name} ({signer_id}) - {sig['timestamp']}")
            
            if not is_valid:
                all_valid = False
            
            signature_results.append({
                'signer_id': signer_id,
                'signer_name': signer_name,
                'timestamp': sig['timestamp'],
                'order': sig['signature_order'],
                'valid': is_valid
            })
        
        # Check if all required signers signed
        signed_by = [sig['signer_id'] for sig in metadata['signatures']]
        all_signed = all(req in signed_by for req in metadata['required_signers'])
        
        if all_valid and all_signed:
            print("\n✓ ALL SIGNATURES VERIFIED!")
            print("  - Document integrity: INTACT")
            print("  - All required signatures: PRESENT")
        else:
            print("\n⚠️  VERIFICATION ISSUES DETECTED")
            if not all_valid:
                print("  - Some signatures are invalid")
            if not all_signed:
                print("  - Not all required signatures present")
        
        return {
            'valid': all_valid and all_signed,
            'document_intact': current_hash == original_hash,
            'all_required_signed': all_signed,
            'signature_results': signature_results,
            'completed': metadata.get('completed', False)
        }
    
    @staticmethod
    def get_pending_signers(multisig_filepath):
        """
        Get list of signers who haven't signed yet
        
        Args:
            multisig_filepath (str): Path to multisig metadata file
            
        Returns:
            list: User IDs of pending signers
        """
        with open(multisig_filepath, 'r') as f:
            metadata = json.load(f)
        
        signed_by = [sig['signer_id'] for sig in metadata['signatures']]
        pending = [req for req in metadata['required_signers'] if req not in signed_by]
        
        return pending
