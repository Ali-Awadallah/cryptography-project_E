"""
Phase 2: Hybrid Encryption Module
Combines AES for file encryption with RSA for key protection
"""
import os
import json
from utils.crypto_utils import CryptoUtils
from user_management import UserManager
from config import DOCUMENTS_DIR


class HybridEncryption:
    """Handles hybrid encryption using AES + RSA"""
    
    @staticmethod
    def encrypt_document(filepath, sender, recipient_id):
        """
        Encrypt a document for a specific recipient
        
        Args:
            filepath (str): Path to the document
            sender (User): Sender user object
            recipient_id (str): Recipient's user ID
            
        Returns:
            dict: Paths to encrypted file and key file
        """
        # Read the document
        with open(filepath, 'rb') as f:
            plaintext = f.read()
        
        # Generate a fresh AES key for this document
        aes_key = CryptoUtils.generate_aes_key()
        
        # Encrypt the document with AES
        encrypted_data = CryptoUtils.encrypt_aes(plaintext, aes_key)
        
        # Get recipient's public key
        recipient_public_key = UserManager.get_public_key(recipient_id)
        if not recipient_public_key:
            raise ValueError(f"Public key not found for recipient: {recipient_id}")
        
        # Encrypt the AES key with recipient's public key
        encrypted_aes_key = CryptoUtils.rsa_encrypt(aes_key, recipient_public_key)
        
        # Save encrypted document
        filename = os.path.basename(filepath)
        encrypted_doc_path = os.path.join(DOCUMENTS_DIR, f"{filename}.enc")
        
        with open(encrypted_doc_path, 'wb') as f:
            f.write(encrypted_data['iv'])
            f.write(encrypted_data['ciphertext'])
        
        # Save encrypted AES key with metadata
        key_metadata = {
            'sender_id': sender.user_id,
            'recipient_id': recipient_id,
            'encrypted_key': encrypted_aes_key.hex(),
            'original_filename': filename
        }
        
        key_file_path = os.path.join(DOCUMENTS_DIR, f"{filename}.key")
        with open(key_file_path, 'w') as f:
            json.dump(key_metadata, f, indent=4)
        
        print(f"\n[Phase 2] Document encrypted for {recipient_id}")
        print(f"  - Encrypted document: {encrypted_doc_path}")
        print(f"  - Encrypted key: {key_file_path}")
        
        return {
            'encrypted_document': encrypted_doc_path,
            'key_file': key_file_path
        }
    
    @staticmethod
    def decrypt_document(encrypted_filepath, key_filepath, recipient):
        """
        Decrypt a document using recipient's private key
        
        Args:
            encrypted_filepath (str): Path to encrypted document
            key_filepath (str): Path to encrypted key file
            recipient (User): Recipient user object with loaded private key
            
        Returns:
            str: Path to decrypted document
        """
        # Load key metadata
        with open(key_filepath, 'r') as f:
            key_metadata = json.load(f)
        
        # Verify recipient
        if key_metadata['recipient_id'] != recipient.user_id:
            raise ValueError("This document is not intended for this recipient")
        
        # Decrypt AES key using recipient's private key
        encrypted_aes_key = bytes.fromhex(key_metadata['encrypted_key'])
        aes_key = CryptoUtils.rsa_decrypt(encrypted_aes_key, recipient.private_key)
        
        # Read encrypted document
        with open(encrypted_filepath, 'rb') as f:
            iv = f.read(16)
            ciphertext = f.read()
        
        # Decrypt document
        plaintext = CryptoUtils.decrypt_aes(iv, ciphertext, aes_key)
        
        # Save decrypted document
        original_filename = key_metadata['original_filename']
        decrypted_path = os.path.join(DOCUMENTS_DIR, f"decrypted_{original_filename}")
        
        with open(decrypted_path, 'wb') as f:
            f.write(plaintext)
        
        print(f"\n[Phase 2] Document decrypted successfully")
        print(f"  - From: {key_metadata['sender_id']}")
        print(f"  - Decrypted file: {decrypted_path}")
        
        return decrypted_path
