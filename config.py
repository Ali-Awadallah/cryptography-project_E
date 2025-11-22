"""
Configuration settings for the Digital Document Signing and Verification System
"""
import os

# Directory paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USERS_DIR = os.path.join(BASE_DIR, "users")
DOCUMENTS_DIR = os.path.join(BASE_DIR, "documents")
PUBLIC_KEYS_DIR = os.path.join(BASE_DIR, "public_keys")
LOGS_DIR = os.path.join(BASE_DIR, "logs")

# Cryptographic settings
RSA_KEY_SIZE = 2048
AES_KEY_SIZE = 32  # 256 bits
HASH_ALGORITHM = "SHA-256"

# File extensions
ENCRYPTED_EXT = ".enc"
SIGNATURE_EXT = ".sig"
METADATA_EXT = ".meta"

# Create necessary directories
for directory in [USERS_DIR, DOCUMENTS_DIR, PUBLIC_KEYS_DIR, LOGS_DIR]:
    os.makedirs(directory, exist_ok=True)
