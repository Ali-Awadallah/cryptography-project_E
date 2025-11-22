QUICKSTART GUIDE
-----------------------------

1. Install dependencies
pip install -r requirements.txt


-----------------------------
2. Run the GUI Client (recommended)
python phase6_gui.py


-----------------------------
3. Run the CLI Demo
python main_demo.py


-----------------------------
4. Run Automated Tests (Phase 5)
python phase5_integration_tests.py

These tests cover:
• Encryption/decryption
• Signing and verification
• Multi-signature workflow
• Wrong-recipient attack
• Tampered document attack

Output appears in the console and in logs/app.log.


-----------------------------
5. Run Real Examples
python examples.py


-----------------------------
6. Auto-Created Folders

The system automatically creates:

users/
public_keys/
signed_docs/
multisig_packages/
temp/
logs/

No manual setup needed.
