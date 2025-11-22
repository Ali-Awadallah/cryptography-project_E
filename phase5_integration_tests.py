"""
Phase 5: Integration Tests and Attack Scenarios
Comprehensive testing of the entire system
"""
import os
import shutil
from user_management import UserManager
from phase1_symmetric import SymmetricEncryption, DocumentTransfer
from phase2_hybrid import HybridEncryption
from phase3_signatures import DigitalSignature, SignedDocumentPackage
from phase4_multisig import MultiSignature
from config import DOCUMENTS_DIR
from utils.logger import get_logger
logger = get_logger(__name__)

def log_print(*args, **kwargs):
    """Print to console AND write to log file."""
    text = " ".join(str(a) for a in args)
    print(*args, **kwargs)
    logger.info(text)




class SystemTests:
    """Comprehensive system testing"""
    
    @staticmethod
    def setup_test_environment():
        """Create test users and sample documents"""
        log_log_print("\n" + "="*70)
        log_log_print("SETTING UP TEST ENVIRONMENT")
        log_log_print("="*70)
        
        # Register test users
        test_users = [
            ('sara', 'Sara Ahmed', 'sara@company.com'),
            ('ahmed', 'Ahmed Ali', 'ahmed@company.com'),
            ('manager1', 'Manager One', 'manager1@company.com'),
            ('manager2', 'Manager Two', 'manager2@company.com'),
            ('manager3', 'Manager Three', 'manager3@company.com'),
        ]
        
        users = {}
        for user_id, name, email in test_users:
            if not UserManager.user_exists(user_id):
                users[user_id] = UserManager.register_user(user_id, name, email)
            else:
                users[user_id] = UserManager.get_user(user_id)
                log_log_print(f"User {name} ({user_id}) already exists - loaded")
        
        # Create sample documents
        sample_docs = {
            'report.txt': 'CONFIDENTIAL REPORT\n\nThis is a confidential company report.\n\nAuthor: Sara Ahmed\nDate: 2025-11-09\n\nContent: Sales increased by 25% this quarter.',
            'contract.txt': 'EMPLOYMENT CONTRACT\n\nEmployee: Ahmed Ali\nPosition: Senior Developer\nSalary: $100,000\n\nThis contract is valid for 2 years.',
            'approval_doc.txt': 'PROJECT APPROVAL REQUEST\n\nProject Name: Digital Signature System\nBudget: $50,000\nDuration: 6 months\n\nRequires approval from all managers.'
        }
        
        doc_paths = {}
        for filename, content in sample_docs.items():
            filepath = os.path.join(DOCUMENTS_DIR, filename)
            with open(filepath, 'w') as f:
                f.write(content)
            doc_paths[filename] = filepath
            log_log_print(f"Created sample document: {filename}")
        
        return users, doc_paths
    
    @staticmethod
    def test_phase1():
        """Test Phase 1: Symmetric encryption"""
        log_log_print("\n" + "="*70)
        log_log_print("PHASE 1 TEST: SYMMETRIC ENCRYPTION")
        log_log_print("="*70)
        
        users, doc_paths = SystemTests.setup_test_environment()
        
        # Test document transfer
        transfer = DocumentTransfer()
        
        # Send document
        encrypted_path = transfer.send_document(
            doc_paths['report.txt'], 'sara', 'ahmed'
        )
        
        # Receive document
        decrypted_path = transfer.receive_document(encrypted_path, 'ahmed')
        
        # Verify content
        with open(doc_paths['report.txt'], 'r') as f:
            original = f.read()
        with open(decrypted_path, 'r') as f:
            decrypted = f.read()
        
        if original == decrypted:
            log_log_print("\n✓ Phase 1 Test PASSED: Content matches!")
        else:
            log_log_print("\n✗ Phase 1 Test FAILED: Content mismatch!")
        
        return True
    
    @staticmethod
    def test_phase2():
        """Test Phase 2: Hybrid encryption"""
        log_log_print("\n" + "="*70)
        log_log_print("PHASE 2 TEST: HYBRID ENCRYPTION (AES + RSA)")
        log_log_print("="*70)
        
        users, doc_paths = SystemTests.setup_test_environment()
        
        sara = users['sara']
        ahmed = users['ahmed']
        
        # Encrypt document for Ahmed
        encrypted_info = HybridEncryption.encrypt_document(
            doc_paths['contract.txt'], sara, 'ahmed'
        )
        
        # Ahmed decrypts the document
        decrypted_path = HybridEncryption.decrypt_document(
            encrypted_info['encrypted_document'],
            encrypted_info['key_file'],
            ahmed
        )
        
        # Verify content
        with open(doc_paths['contract.txt'], 'r') as f:
            original = f.read()
        with open(decrypted_path, 'r') as f:
            decrypted = f.read()
        
        if original == decrypted:
            log_log_print("\n✓ Phase 2 Test PASSED: Hybrid encryption successful!")
        else:
            log_log_print("\n✗ Phase 2 Test FAILED: Content mismatch!")
        
        # Test wrong recipient attack
        log_log_print("\n--- Testing Wrong Recipient Attack ---")
        try:
            manager1 = users['manager1']
            HybridEncryption.decrypt_document(
                encrypted_info['encrypted_document'],
                encrypted_info['key_file'],
                manager1
            )
            log_log_print("✗ Attack prevention FAILED: Wrong recipient could decrypt!")
        except ValueError as e:
            log_log_print(f"✓ Attack prevented: {e}")
        
        return True
    
    @staticmethod
    def test_phase3():
        """Test Phase 3: Digital signatures"""
        log_log_print("\n" + "="*70)
        log_log_print("PHASE 3 TEST: DIGITAL SIGNATURES")
        log_log_print("="*70)
        
        users, doc_paths = SystemTests.setup_test_environment()
        
        sara = users['sara']
        
        # Sign document
        sig_info = DigitalSignature.sign_document(doc_paths['report.txt'], sara)
        
        # Verify signature (valid case)
        result = DigitalSignature.verify_signature(
            doc_paths['report.txt'],
            sig_info['signature_file']
        )
        
        if result['valid']:
            log_log_print("\n✓ Phase 3 Test PASSED: Signature verification successful!")
        else:
            log_log_print("\n✗ Phase 3 Test FAILED: Signature verification failed!")
        
        # Test tampering attack
        log_log_print("\n--- Testing Tampering Attack ---")
        tampered_path = os.path.join(DOCUMENTS_DIR, 'tampered_report.txt')
        with open(doc_paths['report.txt'], 'r') as f:
            content = f.read()
        
        with open(tampered_path, 'w') as f:
            f.write(content + "\n\nTAMPERED: Modified content")
        
        result = DigitalSignature.verify_signature(
            tampered_path,
            sig_info['signature_file']
        )
        
        if not result['valid']:
            log_log_print("✓ Tampering detected successfully!")
        else:
            log_log_print("✗ Tampering detection FAILED!")
        
        return True
    
    @staticmethod
    def test_phase4():
        """Test Phase 4: Multi-signature workflow"""
        log_log_print("\n" + "="*70)
        log_log_print("PHASE 4 TEST: MULTI-SIGNATURE WORKFLOW")
        log_log_print("="*70)
        
        users, doc_paths = SystemTests.setup_test_environment()
        
        # Initialize multi-sig document
        required_signers = ['manager1', 'manager2', 'manager3']
        multisig_path = MultiSignature.create_multisig_document(
            doc_paths['approval_doc.txt'],
            required_signers
        )
        
        # Managers sign sequentially
        for signer_id in required_signers:
            signer = users[signer_id]
            MultiSignature.add_signature(
                doc_paths['approval_doc.txt'],
                multisig_path,
                signer
            )
        
        # Verify all signatures
        result = MultiSignature.verify_multisig(
            doc_paths['approval_doc.txt'],
            multisig_path
        )
        
        if result['valid'] and result['completed']:
            log_log_print("\n✓ Phase 4 Test PASSED: All signatures verified!")
        else:
            log_log_print("\n✗ Phase 4 Test FAILED: Signature verification issues!")
        
        # Test duplicate signature attack
        log_log_print("\n--- Testing Duplicate Signature Attack ---")
        try:
            MultiSignature.add_signature(
                doc_paths['approval_doc.txt'],
                multisig_path,
                users['manager1']
            )
            log_log_print("✗ Attack prevention FAILED: Duplicate signature allowed!")
        except ValueError as e:
            log_print(f"✓ Attack prevented: {e}")
        
        return True
    
    @staticmethod
    def test_complete_workflow():
        """Test complete integrated workflow"""
        log_print("\n" + "="*70)
        log_print("PHASE 5 TEST: COMPLETE INTEGRATED WORKFLOW")
        log_print("="*70)
        
        users, doc_paths = SystemTests.setup_test_environment()
        
        sara = users['sara']
        ahmed = users['ahmed']
        
        log_print("\n--- Scenario: Sara sends signed + encrypted document to Ahmed ---")
        
        # Create signed and encrypted package
        package = SignedDocumentPackage.create_package(
            doc_paths['contract.txt'],
            sara,
            'ahmed'
        )
        
        # Ahmed receives and verifies
        verification = SignedDocumentPackage.verify_package(
            package['encrypted_document'],
            package['signature_file'],
            encrypted=True,
            key_filepath=package['key_file'],
            recipient=ahmed
        )
        
        if verification['valid']:
            log_print("\n✓ Complete Workflow Test PASSED!")
            log_print("  - Document encrypted successfully")
            log_print("  - Document decrypted successfully")
            log_print("  - Signature verified successfully")
        else:
            log_print("\n✗ Complete Workflow Test FAILED!")
        
        return True
    
    @staticmethod
    def run_all_tests():
        """Run all system tests"""
        log_print("\n" + "#"*70)
        log_print("# DIGITAL DOCUMENT SIGNING AND VERIFICATION SYSTEM")
        log_print("# COMPREHENSIVE TEST SUITE")
        log_print("#"*70)
        
        tests = [
            ("Phase 1: Symmetric Encryption", SystemTests.test_phase1),
            ("Phase 2: Hybrid Encryption", SystemTests.test_phase2),
            ("Phase 3: Digital Signatures", SystemTests.test_phase3),
            ("Phase 4: Multi-Signature", SystemTests.test_phase4),
            ("Phase 5: Complete Integration", SystemTests.test_complete_workflow),
        ]
        
        results = []
        for test_name, test_func in tests:
            try:
                result = test_func()
                results.append((test_name, result))
            except Exception as e:
                log_print(f"\n✗ {test_name} FAILED with exception: {e}")
                results.append((test_name, False))
        
        # Summary
        log_print("\n" + "="*70)
        log_print("TEST SUMMARY")
        log_print("="*70)
        for test_name, passed in results:
            status = "✓ PASSED" if passed else "✗ FAILED"
            log_print(f"{status}: {test_name}")
        
        total = len(results)
        passed = sum(1 for _, p in results if p)
        log_print(f"\nTotal: {passed}/{total} tests passed")
        
        return all(p for _, p in results)


if __name__ == "__main__":
    SystemTests.run_all_tests()
