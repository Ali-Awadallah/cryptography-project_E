"""
Example Use Cases - Real-world scenarios demonstrating the system
"""

from user_management import UserManager
from phase3_signatures import DigitalSignature, SignedDocumentPackage
from phase4_multisig import MultiSignature
import os
from config import DOCUMENTS_DIR


def example_1_contract_signing():
    """
    Use Case 1: Employment Contract
    Sara (HR) creates and signs an employment contract for Ahmed
    """
    print("\n" + "="*70)
    print("EXAMPLE 1: Employment Contract Signing")
    print("="*70)
    
    # Setup users
    if not UserManager.user_exists('sara'):
        sara = UserManager.register_user('sara', 'Sara Ahmed', 'sara@company.com')
    else:
        sara = UserManager.get_user('sara')
    
    if not UserManager.user_exists('ahmed'):
        ahmed = UserManager.register_user('ahmed', 'Ahmed Ali', 'ahmed@company.com')
    else:
        ahmed = UserManager.get_user('ahmed')
    
    # Create contract
    contract = """
EMPLOYMENT CONTRACT

Employee: Ahmed Ali
Position: Senior Software Developer
Department: Engineering
Start Date: January 1, 2026
Salary: $120,000 per annum

TERMS:
- Full-time position (40 hours/week)
- Remote work allowed 3 days/week
- Annual leave: 25 days
- Health insurance included
- Stock options: 1000 shares vesting over 4 years

Signed by: HR Department
Date: November 9, 2025
    """
    
    contract_path = os.path.join(DOCUMENTS_DIR, 'employment_contract.txt')
    with open(contract_path, 'w', encoding='utf-8') as f:
        f.write(contract)
    
    print("\n1. Sara (HR) signs the employment contract...")
    sig_info = DigitalSignature.sign_document(contract_path, sara)
    
    print("\n2. Ahmed receives and verifies the contract...")
    result = DigitalSignature.verify_signature(contract_path, sig_info['signature_file'])
    
    if result['valid']:
        print("\n✓ Contract verified successfully!")
        print(f"  Signed by: {result['signer_name']}")
        print(f"  Timestamp: {result['timestamp']}")
        print("\nAhmed can now trust this is an authentic company document.")


def example_2_confidential_report():
    """
    Use Case 2: Confidential Financial Report
    CEO sends encrypted and signed quarterly report to Board
    """
    print("\n" + "="*70)
    print("EXAMPLE 2: Confidential Financial Report")
    print("="*70)
    
    # Setup users
    if not UserManager.user_exists('ceo'):
        ceo = UserManager.register_user('ceo', 'John CEO', 'ceo@company.com')
    else:
        ceo = UserManager.get_user('ceo')
    
    if not UserManager.user_exists('board_member'):
        board = UserManager.register_user('board_member', 'Board Member', 'board@company.com')
    else:
        board = UserManager.get_user('board_member')
    
    # Create report
    report = """
QUARTERLY FINANCIAL REPORT - Q4 2025
CONFIDENTIAL - BOARD MEMBERS ONLY

Revenue: $15.2M (↑ 25% YoY)
Net Profit: $3.8M (↑ 30% YoY)
Operating Margin: 25%

KEY HIGHLIGHTS:
- New product launch exceeded targets by 40%
- Customer acquisition cost reduced by 15%
- Enterprise clients: 125 (+30 this quarter)

RISKS:
- Market competition increasing
- Supply chain challenges in Q1 2026

RECOMMENDATION: Approve expansion budget of $5M

This report contains confidential information.
Unauthorized disclosure is prohibited.
    """
    
    report_path = os.path.join(DOCUMENTS_DIR, 'financial_report_q4.txt')
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print("\n1. CEO creates and signs the confidential report...")
    print("2. CEO encrypts it specifically for board member...")
    
    package = SignedDocumentPackage.create_package(
        report_path, ceo, 'board_member'
    )
    
    print("\n3. Board member receives the encrypted report...")
    print("4. System verifies signature and decrypts...")
    
    verification = SignedDocumentPackage.verify_package(
        package['encrypted_document'],
        package['signature_file'],
        encrypted=True,
        key_filepath=package['key_file'],
        recipient=board
    )
    
    if verification['valid']:
        print("\n✓ Report verified and decrypted successfully!")
        print("  - Source: Confirmed from CEO")
        print("  - Integrity: Document unmodified")
        print("  - Confidentiality: Only board member could decrypt")


def example_3_multi_approval():
    """
    Use Case 3: Budget Approval Workflow
    Project requires approval from multiple department heads
    """
    print("\n" + "="*70)
    print("EXAMPLE 3: Multi-Manager Budget Approval")
    print("="*70)
    
    # Setup managers
    managers = [
        ('tech_manager', 'David Tech', 'david@company.com'),
        ('finance_manager', 'Emily Finance', 'emily@company.com'),
        ('ops_manager', 'Robert Operations', 'robert@company.com'),
    ]
    
    for mgr_id, name, email in managers:
        if not UserManager.user_exists(mgr_id):
            UserManager.register_user(mgr_id, name, email)
    
    # Create budget request
    budget_request = """
PROJECT BUDGET APPROVAL REQUEST

Project: Customer Portal Redesign
Requested by: Engineering Team
Total Budget: $200,000

BREAKDOWN:
- UI/UX Design: $40,000
- Frontend Development: $80,000
- Backend Development: $50,000
- Testing & QA: $20,000
- Contingency (5%): $10,000

TIMELINE: 4 months
EXPECTED ROI: Customer satisfaction +40%, Support costs -25%

APPROVALS REQUIRED:
✓ Technical Manager (David Tech)
✓ Finance Manager (Emily Finance)
✓ Operations Manager (Robert Operations)

All three signatures required to proceed.
    """
    
    request_path = os.path.join(DOCUMENTS_DIR, 'budget_request.txt')
    with open(request_path, 'w', encoding='utf-8') as f:
        f.write(budget_request)
    
    print("\n1. Initializing multi-signature approval workflow...")
    
    required_signers = ['tech_manager', 'finance_manager', 'ops_manager']
    multisig_file = MultiSignature.create_multisig_document(
        request_path, required_signers
    )
    
    print("\n2. Each manager reviews and signs the request...")
    
    # Each manager signs
    for mgr_id, name, _ in managers:
        manager = UserManager.get_user(mgr_id)
        print(f"\n   {name} reviewing and signing...")
        
        result = MultiSignature.add_signature(
            request_path, multisig_file, manager
        )
        
        print(f"   ✓ Signed ({result['signatures_count']}/{result['required_count']})")
    
    print("\n3. Verifying all signatures before proceeding...")
    
    verification = MultiSignature.verify_multisig(request_path, multisig_file)
    
    if verification['valid']:
        print("\n✓ Budget request approved!")
        print("  All required signatures verified")
        print("  Project can proceed with $200,000 budget")
        print("\n  Signature Timeline:")
        for sig in verification['signature_results']:
            print(f"    [{sig['order']}] {sig['signer_name']} - {sig['timestamp']}")


def example_4_certificate_issuance():
    """
    Use Case 4: Digital Certificate Issuance
    University issues a digitally signed academic certificate
    """
    print("\n" + "="*70)
    print("EXAMPLE 4: Academic Certificate Issuance")
    print("="*70)
    
    # Setup users
    if not UserManager.user_exists('university'):
        university = UserManager.register_user('university', 'Tech University', 'admin@university.edu')
    else:
        university = UserManager.get_user('university')
    
    if not UserManager.user_exists('student'):
        student = UserManager.register_user('student', 'Alice Student', 'alice@student.edu')
    else:
        student = UserManager.get_user('student')
    
    # Create certificate
    certificate = """
╔════════════════════════════════════════════════════════════╗
║                    TECH UNIVERSITY                         ║
║              OFFICIAL ACADEMIC CERTIFICATE                 ║
╚════════════════════════════════════════════════════════════╝

Certificate ID: TU-2025-CS-4892
Date Issued: November 9, 2025

This certifies that

                        ALICE STUDENT

has successfully completed the degree program:

            Bachelor of Science in Computer Science
                    With High Honors (GPA: 3.9/4.0)

Specialization: Cybersecurity and Cryptography

Major Achievements:
- Dean's List: All semesters
- Research: Published paper on Applied Cryptography
- Capstone: Digital Document Security System (Grade: A+)

This certificate is digitally signed and can be verified 
using the university's public key.

Issued by: Tech University Registrar
Digital Signature: Attached
Verification: registrar@university.edu
    """
    
    cert_path = os.path.join(DOCUMENTS_DIR, 'degree_certificate.txt')
    with open(cert_path, 'w', encoding='utf-8') as f:
        f.write(certificate)
    
    print("\n1. University signs the academic certificate...")
    sig_info = DigitalSignature.sign_document(cert_path, university)
    
    print("\n2. Student receives the signed certificate...")
    print("3. Student can share with employers for verification...")
    
    print("\n4. Employer verifies the certificate authenticity...")
    result = DigitalSignature.verify_signature(cert_path, sig_info['signature_file'])
    
    if result['valid']:
        print("\n✓ Certificate verified as authentic!")
        print(f"  Issued by: {result['signer_name']}")
        print(f"  Issue date: {result['timestamp']}")
        print("\n  Benefits:")
        print("  - Cannot be forged (cryptographic signature)")
        print("  - Cannot be altered (hash verification)")
        print("  - Instantly verifiable by anyone")
        print("  - No need to contact university for verification")


def example_5_legal_document():
    """
    Use Case 5: Legal Agreement with Multiple Parties
    Non-disclosure agreement signed by company and contractor
    """
    print("\n" + "="*70)
    print("EXAMPLE 5: Legal NDA with Multiple Signatures")
    print("="*70)
    
    # Setup parties
    if not UserManager.user_exists('company_legal'):
        company = UserManager.register_user('company_legal', 'Company Legal Dept', 'legal@company.com')
    else:
        company = UserManager.get_user('company_legal')
    
    if not UserManager.user_exists('contractor'):
        contractor = UserManager.register_user('contractor', 'Jane Contractor', 'jane@contractor.com')
    else:
        contractor = UserManager.get_user('contractor')
    
    # Create NDA
    nda = """
NON-DISCLOSURE AGREEMENT (NDA)

This Non-Disclosure Agreement (the "Agreement") is entered into 
as of November 9, 2025, by and between:

PARTY A: Tech Solutions Inc. ("Company")
PARTY B: Jane Contractor ("Contractor")

1. CONFIDENTIAL INFORMATION
   The Company may disclose proprietary information including 
   trade secrets, business strategies, and technical data.

2. OBLIGATIONS
   The Contractor agrees to:
   - Maintain strict confidentiality
   - Not disclose to third parties
   - Use only for authorized purposes
   - Return all materials upon termination

3. TERM
   This agreement remains in effect for 5 years from the date 
   of signing.

4. CONSEQUENCES
   Breach of this agreement may result in legal action and 
   monetary damages.

5. DIGITAL SIGNATURES
   This agreement is executed via digital signatures which have 
   the same legal effect as handwritten signatures.

Both parties must sign for the agreement to be valid.
    """
    
    nda_path = os.path.join(DOCUMENTS_DIR, 'nda_agreement.txt')
    with open(nda_path, 'w', encoding='utf-8') as f:
        f.write(nda)
    
    print("\n1. Creating NDA requiring signatures from both parties...")
    
    required_signers = ['company_legal', 'contractor']
    multisig_file = MultiSignature.create_multisig_document(nda_path, required_signers)
    
    print("\n2. Company legal department signs first...")
    MultiSignature.add_signature(nda_path, multisig_file, company)
    
    print("\n3. Contractor signs second...")
    result = MultiSignature.add_signature(nda_path, multisig_file, contractor)
    
    if result['completed']:
        print("\n4. Verifying both signatures...")
        verification = MultiSignature.verify_multisig(nda_path, multisig_file)
        
        if verification['valid']:
            print("\n✓ NDA fully executed!")
            print("  Both parties have signed")
            print("  Agreement is now legally binding")
            print("  - Cannot be repudiated (non-repudiation)")
            print("  - Cannot be altered (integrity protection)")
            print("  - Timestamped for legal record")


def run_all_examples():
    """Run all example use cases"""
    print("\n")
    print("╔" + "═"*68 + "╗")
    print("║" + " "*68 + "║")
    print("║" + "  REAL-WORLD USE CASE EXAMPLES".center(68) + "║")
    print("║" + "  Digital Document Signing System".center(68) + "║")
    print("║" + " "*68 + "║")
    print("╚" + "═"*68 + "╝")
    
    examples = [
        example_1_contract_signing,
        example_2_confidential_report,
        example_3_multi_approval,
        example_4_certificate_issuance,
        example_5_legal_document,
    ]
    
    for example_func in examples:
        try:
            example_func()
            input("\nPress Enter to continue to next example...")
        except Exception as e:
            print(f"\nError in example: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "="*70)
    print("ALL EXAMPLES COMPLETED")
    print("="*70)
    print("\nThese examples demonstrate:")
    print("  ✓ Employment contracts")
    print("  ✓ Confidential financial reports")
    print("  ✓ Multi-manager approvals")
    print("  ✓ Academic certificates")
    print("  ✓ Legal agreements")
    print("\nThe system provides:")
    print("  • Authenticity (digital signatures)")
    print("  • Integrity (tamper detection)")
    print("  • Confidentiality (encryption)")
    print("  • Non-repudiation (cannot deny signing)")
    print("  • Multi-party workflows (sequential signatures)")


if __name__ == "__main__":
    run_all_examples()
