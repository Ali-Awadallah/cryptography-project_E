Digital Document Signing & Verification System
A DACS 3101 – Applied Cryptography Project

This project implements a complete Digital Document Signing, Verification, and Secure Sharing System following the official course requirements.

It provides:
• Secure AES-256 encrypted document transfer
• Hybrid AES + RSA encryption
• Digital signing and verification
• Multi-signature (approval chain) workflows
• Optional Tkinter GUI
• Attack scenario testing (wrong recipient, tampering)

------------------------------------------------------------
PROJECT STRUCTURE
------------------------------------------------------------

Project_E/
│
├── phase1_symmetric.py
├── phase2_hybrid.py
├── phase3_signatures.py
├── phase4_multisig.py
├── phase5_integration_tests.py
├── phase6_gui.py
│
├── main_demo.py
├── examples.py
│
├── utils/
│   ├── crypto_utils.py
│   └── logger.py
│
├── user_management.py
├── config.py
├── README.md
└── QUICKSTART.md


------------------------------------------------------------
INSTALL & RUN
------------------------------------------------------------

Install dependencies:
pip install -r requirements.txt

------------------------------------------------------------
Option 1 — Launch GUI (easiest)
python phase6_gui.py

Option 2 — Run interactive demos
python main_demo.py

Option 3 — Run automated tests
python phase5_integration_tests.py

Option 4 — See real examples
python examples.py


------------------------------------------------------------
CLIENT SOURCE CODE FILE (REQUIRED DELIVERABLE)
------------------------------------------------------------

This project includes two client applications:

Primary Client:   phase6_gui.py
Secondary Client: main_demo.py

These satisfy the "Client Source Code File" deliverable.


------------------------------------------------------------
SYSTEM TESTS (PHASE 5)
------------------------------------------------------------

Automatically tests:
• Symmetric encryption
• Hybrid encryption
• Signing and verification
• Multi-signature workflow
• Wrong-recipient attack
• Tampered document attack


------------------------------------------------------------
LOGGING
------------------------------------------------------------

All logs are written to:

logs/app.log

Logs include registration, signing, verification, and test outcomes.


------------------------------------------------------------
LICENSE
------------------------------------------------------------

Educational use only (DACS 3101).
