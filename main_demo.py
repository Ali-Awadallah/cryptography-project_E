"""
Main Demo Application
Digital Document Signing and Verification System
Complete demonstration of all phases
"""
import os
import sys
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



def print_header(title):
    """Print a formatted header"""
    log_print("\n" + "="*70)
    log_print(f"  {title}")
    log_print("="*70 + "\n")


def print_section(title):
    """Print a formatted section"""
    log_print("\n" + "-"*70)
    log_print(f"  {title}")
    log_print("-"*70 + "\n")


def create_sample_document(filename, content):
    """Create a sample document"""
    filepath = os.path.join(DOCUMENTS_DIR, filename)
    with open(filepath, 'w') as f:
        f.write(content)
    return filepath


def demo_user_registration():
    """Demo: User registration and key generation"""
    print_header("DEMO: USER REGISTRATION AND KEY GENERATION")
    
    # Register users
    users_data = [
        ('sara', 'Sara Ahmed', 'sara@company.com'),
        ('ahmed', 'Ahmed Ali', 'ahmed@company.com'),
        ('manager1', 'David Brown', 'david@company.com'),
        ('manager2', 'Emily Chen', 'emily@company.com'),
        ('manager3', 'John Smith', 'john@company.com'),
    ]
    
    users = {}
    for user_id, name, email in users_data:
        log_print(f"Registering user: {name}...")
        user = None

        # If user folder exists, try to load it
        if UserManager.user_exists(user_id):
            try:
                user = UserManager.get_user(user_id)
            except Exception as e:
                logger.warning(
                    f"Failed to load existing user '{user_id}': {e}. Re-registering user."
                )

        # If user doesn't exist or failed to load → register fresh
        if user is None:
            user = UserManager.register_user(user_id, name, email)
            log_print("  → User registered with new RSA key pair")
        else:
            log_print("  → User already exists, loaded successfully")

        users[user_id] = user
    
    log_print("\n✓ All users registered successfully!")
    log_print(f"Total users: {len(users)}")
    
    return users



def demo_phase1(users):
    """Demo: Phase 1 - Symmetric Encryption"""
    print_header("PHASE 1: SYMMETRIC ENCRYPTION (AES)")
    
    # Create a sample document
    doc_content = """
CONFIDENTIAL BUSINESS REPORT
=============================

Date: November 9, 2025
Author: Sara Ahmed
Department: Sales

Executive Summary:
------------------
This quarter showed exceptional growth with a 25% increase in revenue.
Key achievements include:
- New client acquisitions: 15
- Customer retention rate: 95%
- Market share growth: 3%

This document is confidential and for internal use only.
    """
    
    doc_path = create_sample_document("business_report.txt", doc_content)
    log_print(f"Created sample document: {doc_path}")
    
    # Demonstrate symmetric encryption transfer
    print_section("Document Transfer with Symmetric Encryption")
    
    transfer = DocumentTransfer()
    
    # Sara sends to Ahmed
    log_print("\n1. Sara encrypts the document...")
    encrypted_path = transfer.send_document(doc_path, 'sara', 'ahmed')
    
    log_print("\n2. Ahmed receives and decrypts the document...")
    decrypted_path = transfer.receive_document(encrypted_path, 'ahmed')
    
    # Verify content
    with open(doc_path, 'r') as f:
        original = f.read()
    with open(decrypted_path, 'r') as f:
        received = f.read()
    
    if original == received:
        log_print("\n✓ Phase 1 Complete: Document successfully transferred with AES encryption!")
    else:
        log_print("\n✗ Error: Content mismatch!")


def demo_phase2(users):
    """Demo: Phase 2 - Hybrid Encryption"""
    print_header("PHASE 2: HYBRID ENCRYPTION (AES + RSA)")
    
    # Create employment contract
    contract_content = """
EMPLOYMENT CONTRACT
===================

This Employment Contract is made between:

Employer: Tech Solutions Inc.
Employee: Ahmed Ali
Position: Senior Software Developer
Start Date: January 1, 2026
Salary: $120,000 per annum

Terms and Conditions:
---------------------
1. The employee agrees to work full-time (40 hours per week)
2. Annual leave: 25 days
3. Health insurance provided
4. Contract duration: 2 years

Signed electronically via Digital Signature System
    """
    
    contract_path = create_sample_document("employment_contract.txt", contract_content)
    log_print(f"Created employment contract: {contract_path}")
    
    print_section("Per-Recipient Key Protection")
    
    sara = users['sara']
    ahmed = users['ahmed']
    
    # Sara encrypts for Ahmed
    log_print("\n1. Sara encrypts the contract specifically for Ahmed...")
    log_print("   - Generating fresh AES key for this document")
    log_print("   - Encrypting document with AES-256")
    log_print("   - Encrypting AES key with Ahmed's RSA public key")
    
    encrypted_info = HybridEncryption.encrypt_document(contract_path, sara, 'ahmed')
    
    log_print("\n2. Ahmed decrypts the contract...")
    log_print("   - Using his RSA private key to decrypt the AES key")
    log_print("   - Using the AES key to decrypt the document")
    
    decrypted_path = HybridEncryption.decrypt_document(
        encrypted_info['encrypted_document'],
        encrypted_info['key_file'],
        ahmed
    )
    
    # Verify content
    with open(contract_path, 'r') as f:
        original = f.read()
    with open(decrypted_path, 'r') as f:
        received = f.read()
    
    if original == received:
        log_print("\n✓ Phase 2 Complete: Hybrid encryption successful!")
    
    # Demonstrate security
    print_section("Security Test: Wrong Recipient")
    log_print("\nAttempting to decrypt with wrong recipient (Manager 1)...")
    
    try:
        manager1 = users['manager1']
        HybridEncryption.decrypt_document(
            encrypted_info['encrypted_document'],
            encrypted_info['key_file'],
            manager1
        )
        log_print("✗ SECURITY FAILURE: Wrong recipient could decrypt!")
    except ValueError as e:
        log_print(f"✓ Security working: {e}")


def demo_phase3(users):
    """Demo: Phase 3 - Digital Signatures"""
    print_header("PHASE 3: DIGITAL SIGNATURES AND INTEGRITY VERIFICATION")
    
    # Create a certificate
    certificate_content = """
PROFESSIONAL CERTIFICATION
==========================

Certificate ID: CERT-2025-001
Issued to: Ahmed Ali
Course: Advanced Cryptography and Security
Institution: Tech University
Grade: A+
Date Issued: November 9, 2025

This certifies that the above-named individual has successfully 
completed the course requirements and demonstrated proficiency in:
- Public Key Infrastructure (PKI)
- Digital Signatures
- Encryption Algorithms
- Security Protocols

Issuing Authority: Sara Ahmed, Director
    """
    
    cert_path = create_sample_document("certificate.txt", certificate_content)
    log_print(f"Created certificate: {cert_path}")
    
    sara = users['sara']
    
    print_section("Document Signing Process")
    
    log_print("\n1. Sara signs the certificate...")
    log_print("   - Computing SHA-256 hash of the document")
    log_print("   - Signing the hash with Sara's RSA private key")
    log_print("   - Creating signature metadata with timestamp")
    
    sig_info = DigitalSignature.sign_document(cert_path, sara)
    
    log_print("\n2. Verifying the signature...")
    log_print("   - Recomputing SHA-256 hash")
    log_print("   - Verifying signature with Sara's public key")
    
    result = DigitalSignature.verify_signature(cert_path, sig_info['signature_file'])
    
    if result['valid']:
        log_print("\n✓ Signature verified: Document is authentic and unmodified!")
    
    # Demonstrate tampering detection
    print_section("Security Test: Tampering Detection")
    
    tampered_path = create_sample_document("certificate_tampered.txt", 
                                          certificate_content + "\n\nGrade changed to: A++")
    
    log_print("\n1. Attempting to verify tampered document...")
    result = DigitalSignature.verify_signature(tampered_path, sig_info['signature_file'])
    
    if not result['valid']:
        log_print("✓ Tampering detected successfully!")
    else:
        log_print("✗ SECURITY FAILURE: Tampering not detected!")


def demo_phase4(users):
    """Demo: Phase 4 - Multi-Signature Workflow"""
    print_header("PHASE 4: MULTI-SIGNATURE APPROVAL WORKFLOW")
    
    # Create approval document
    approval_content = """
PROJECT BUDGET APPROVAL REQUEST
================================

Project Name: Digital Document Security System
Requested by: Development Team
Budget Amount: $75,000

Budget Breakdown:
-----------------
- Software Licenses: $15,000
- Cloud Infrastructure: $20,000
- Development Resources: $30,000
- Testing and QA: $10,000

Timeline: 6 months
Expected ROI: 200%

APPROVAL REQUIRED FROM:
-----------------------
1. Manager 1 (David Brown) - Technical Director
2. Manager 2 (Emily Chen) - Financial Controller
3. Manager 3 (John Smith) - Operations Manager

This document requires signatures from all three managers.
    """
    
    approval_path = create_sample_document("budget_approval.txt", approval_content)
    log_print(f"Created approval request: {approval_path}")
    
    print_section("Multi-Signature Process")
    
    # Initialize multi-sig document
    required_signers = ['manager1', 'manager2', 'manager3']
    
    log_print("\n1. Initializing multi-signature workflow...")
    log_print(f"   Required signers: {', '.join(required_signers)}")
    
    multisig_path = MultiSignature.create_multisig_document(approval_path, required_signers)
    
    # Each manager signs
    log_print("\n2. Collecting signatures from managers...")
    
    for i, manager_id in enumerate(required_signers, 1):
        manager = users[manager_id]
        log_print(f"\n   Signature {i}/3: {manager.name} signing...")
        
        result = MultiSignature.add_signature(approval_path, multisig_path, manager)
        
        log_print(f"   → Signed successfully ({result['signatures_count']}/{result['required_count']})")
        
        if result['completed']:
            log_print("\n   ✓ All required signatures collected!")
    
    # Verify all signatures
    print_section("Verification of All Signatures")
    
    log_print("\nVerifying the complete signature chain...")
    
    verification = MultiSignature.verify_multisig(approval_path, multisig_path)
    
    if verification['valid']:
        log_print("\n✓ Phase 4 Complete: All signatures verified!")
        log_print("  Document approved by all required managers")
    
    # Test unauthorized signer
    print_section("Security Test: Unauthorized Signer")
    
    log_print("\nAttempting to add signature from unauthorized user (Sara)...")
    try:
        sara = users['sara']
        MultiSignature.add_signature(approval_path, multisig_path, sara)
        log_print("✗ SECURITY FAILURE: Unauthorized signature accepted!")
    except ValueError as e:
        log_print(f"✓ Security working: {e}")


def demo_phase5(users):
    """Demo: Phase 5 - Complete Integration"""
    print_header("PHASE 5: COMPLETE INTEGRATED WORKFLOW")
    
    # Create a sensitive document
    sensitive_content = """
MERGER & ACQUISITION CONFIDENTIAL BRIEF
========================================

Classification: TOP SECRET
Date: November 9, 2025
Author: Sara Ahmed, CEO

PROPOSED ACQUISITION: TechStart Inc.
------------------------------------

Acquisition Price: $50 Million
Target Completion: Q1 2026

Strategic Benefits:
-------------------
- Market expansion: 40% increase
- Technology portfolio enhancement
- Talent acquisition: 150 engineers
- Revenue projection: +$20M annually

This document contains highly confidential information.
Distribution limited to Board of Directors only.

Digital Signature Required: CEO
Encryption Required: For Board Members Only
    """
    
    doc_path = create_sample_document("merger_brief.txt", sensitive_content)
    log_print(f"Created confidential document: {doc_path}")
    
    sara = users['sara']
    ahmed = users['ahmed']
    
    print_section("Complete Workflow: Sign + Encrypt + Send")
    
    log_print("\n1. Sara (CEO) signs the document...")
    log_print("   - Computing document hash")
    log_print("   - Creating digital signature")
    
    log_print("\n2. Encrypting for specific recipient (Ahmed, Board Member)...")
    log_print("   - Generating fresh AES session key")
    log_print("   - Encrypting document with AES")
    log_print("   - Encrypting session key with Ahmed's public key")
    
    package = SignedDocumentPackage.create_package(doc_path, sara, 'ahmed')
    
    log_print("\n3. Document package ready for secure transmission:")
    log_print(f"   ✓ Signed by: {sara.name}")
    log_print(f"   ✓ Encrypted for: {ahmed.name}")
    log_print(f"   ✓ Files: {os.path.basename(package['encrypted_document'])}, "
          f"{os.path.basename(package['key_file'])}, {os.path.basename(package['signature_file'])}")
    
    print_section("Recipient Side: Decrypt + Verify")
    
    log_print("\n4. Ahmed receives the package and verifies...")
    log_print("   - Decrypting with his private key")
    log_print("   - Verifying signature with Sara's public key")
    log_print("   - Checking document integrity")
    
    verification = SignedDocumentPackage.verify_package(
        package['encrypted_document'],
        package['signature_file'],
        encrypted=True,
        key_filepath=package['key_file'],
        recipient=ahmed
    )
    
    if verification['valid']:
        log_print("\n✓ Phase 5 Complete: Full workflow successful!")
        log_print("  - Source authenticated (Sara)")
        log_print("  - Content integrity verified")
        log_print("  - Confidentiality maintained (encryption)")
        log_print("  - Non-repudiation ensured (digital signature)")


def demo_attack_scenarios(users):
    """Demo: Attack Scenarios and Security Testing"""
    print_header("SECURITY TESTING: ATTACK SCENARIOS")
    
    # Test various attacks
    tests = [
        ("Man-in-the-Middle Attack", test_mitm_attack),
        ("Document Tampering Attack", test_tampering_attack),
        ("Unauthorized Recipient Attack", test_wrong_recipient),
        ("Replay Attack", test_replay_attack),
    ]
    
    results = []
    for test_name, test_func in tests:
        print_section(f"Testing: {test_name}")
        try:
            result = test_func(users)
            results.append((test_name, result))
        except Exception as e:
            log_print(f"Test error: {e}")
            results.append((test_name, False))
    
    print_section("Security Test Results")
    for test_name, passed in results:
        status = "✓ PROTECTED" if passed else "✗ VULNERABLE"
        log_print(f"{status}: {test_name}")


def test_mitm_attack(users):
    """Test man-in-the-middle attack prevention"""
    doc_path = create_sample_document("secret.txt", "Secret information")
    sara = users['sara']
    ahmed = users['ahmed']
    
    log_print("Scenario: Attacker intercepts and modifies encrypted document...")
    
    package = SignedDocumentPackage.create_package(doc_path, sara, 'ahmed')
    
    # Simulate tampering with encrypted file
    with open(package['encrypted_document'], 'rb') as f:
        encrypted_data = bytearray(f.read())
    
    # Flip some bits (simulate tampering)
    if len(encrypted_data) > 100:
        encrypted_data[50] ^= 0xFF
    
    tampered_path = package['encrypted_document'] + ".tampered"
    with open(tampered_path, 'wb') as f:
        f.write(encrypted_data)
    
    # Try to verify
    try:
        SignedDocumentPackage.verify_package(
            tampered_path,
            package['signature_file'],
            encrypted=True,
            key_filepath=package['key_file'],
            recipient=ahmed
        )
        log_print("✗ Attack succeeded: Tampered data accepted!")
        return False
    except Exception:
        log_print("✓ Attack prevented: Tampering detected!")
        return True


def test_tampering_attack(users):
    """Test document tampering detection"""
    doc_path = create_sample_document("invoice.txt", "Amount: $100")
    sara = users['sara']
    
    log_print("Scenario: Attacker modifies signed document...")
    
    sig_info = DigitalSignature.sign_document(doc_path, sara)
    
    # Tamper with document
    tampered_path = create_sample_document("invoice_tampered.txt", "Amount: $10000")
    
    # Try to verify
    result = DigitalSignature.verify_signature(tampered_path, sig_info['signature_file'])
    
    if not result['valid']:
        log_print("✓ Attack prevented: Document modification detected!")
        return True
    else:
        log_print("✗ Attack succeeded: Tampering not detected!")
        return False


def test_wrong_recipient(users):
    """Test wrong recipient protection"""
    doc_path = create_sample_document("confidential.txt", "Confidential data")
    sara = users['sara']
    ahmed = users['ahmed']
    manager1 = users['manager1']
    
    log_print("Scenario: Wrong recipient tries to decrypt document...")
    
    package = HybridEncryption.encrypt_document(doc_path, sara, 'ahmed')
    
    # Wrong recipient tries to decrypt
    try:
        HybridEncryption.decrypt_document(
            package['encrypted_document'],
            package['key_file'],
            manager1
        )
        log_print("✗ Attack succeeded: Wrong recipient could decrypt!")
        return False
    except Exception:
        log_print("✓ Attack prevented: Wrong recipient rejected!")
        return True


def test_replay_attack(users):
    """Test replay attack prevention"""
    doc_path = create_sample_document("transaction.txt", "Transfer $1000")
    manager1 = users['manager1']
    manager2 = users['manager2']
    manager3 = users['manager3']
    
    log_print("Scenario: Attacker tries to replay/duplicate signatures...")
    
    required_signers = ['manager1', 'manager2', 'manager3']
    multisig_path = MultiSignature.create_multisig_document(doc_path, required_signers)
    
    # First signature
    MultiSignature.add_signature(doc_path, multisig_path, manager1)
    
    # Try to add same signature again
    try:
        MultiSignature.add_signature(doc_path, multisig_path, manager1)
        log_print("✗ Attack succeeded: Duplicate signature accepted!")
        return False
    except ValueError:
        log_print("✓ Attack prevented: Duplicate signature rejected!")
        return True


def main_menu():
    """Display main menu and run demos"""
    log_print("\n")
    log_print("╔" + "═"*68 + "╗")
    log_print("║" + " "*68 + "║")
    log_print("║" + "  DIGITAL DOCUMENT SIGNING AND VERIFICATION SYSTEM".center(68) + "║")
    log_print("║" + "  Complete Demonstration".center(68) + "║")
    log_print("║" + " "*68 + "║")
    log_print("╚" + "═"*68 + "╝")
    
    log_print("\nAvailable Demos:")
    log_print("  1. User Registration & Key Generation")
    log_print("  2. Phase 1: Symmetric Encryption (AES)")
    log_print("  3. Phase 2: Hybrid Encryption (AES + RSA)")
    log_print("  4. Phase 3: Digital Signatures")
    log_print("  5. Phase 4: Multi-Signature Workflow")
    log_print("  6. Phase 5: Complete Integration")
    log_print("  7. Security Testing: Attack Scenarios")
    log_print("  8. Run All Demos")
    log_print("  9. Launch GUI Application")
    log_print("  0. Exit")
    
    choice = input("\nEnter your choice (0-9): ").strip()
    
    return choice


def run_all_demos():
    """Run all demonstrations"""
    print_header("RUNNING COMPLETE DEMONSTRATION SUITE")
    
    # Register users first
    users = demo_user_registration()
    
    # Run all phase demos
    demo_phase1(users)
    demo_phase2(users)
    demo_phase3(users)
    demo_phase4(users)
    demo_phase5(users)
    demo_attack_scenarios(users)
    
    print_header("ALL DEMONSTRATIONS COMPLETED SUCCESSFULLY!")


def main():
    """Main application entry point"""
    while True:
        choice = main_menu()
        
        if choice == '0':
            log_print("\nThank you for using the Digital Document Signing System!")
            break
        elif choice == '1':
            demo_user_registration()
        elif choice == '2':
            users = demo_user_registration()
            demo_phase1(users)
        elif choice == '3':
            users = demo_user_registration()
            demo_phase2(users)
        elif choice == '4':
            users = demo_user_registration()
            demo_phase3(users)
        elif choice == '5':
            users = demo_user_registration()
            demo_phase4(users)
        elif choice == '6':
            users = demo_user_registration()
            demo_phase5(users)
        elif choice == '7':
            users = demo_user_registration()
            demo_attack_scenarios(users)
        elif choice == '8':
            run_all_demos()
        elif choice == '9':
            log_print("\nLaunching GUI Application...")
            from phase6_gui import main as gui_main
            gui_main()
        else:
            log_print("\n✗ Invalid choice. Please try again.")
        
        if choice != '9' and choice != '0':
            input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()
