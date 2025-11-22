"""
Phase 1: Symmetric Encryption Module
Handles AES encryption and decryption of documents
"""
import os
from utils.crypto_utils import CryptoUtils
from config import DOCUMENTS_DIR


class SymmetricEncryption:
    """Handles symmetric encryption operations"""
    
    def __init__(self, shared_key=None):
        """
        Initialize with a shared AES key
        
        Args:
            shared_key (bytes): Shared AES key (if None, generates a new one)
        """
        self.shared_key = shared_key if shared_key else CryptoUtils.generate_aes_key()
    
    def encrypt_file(self, input_filepath, output_filepath=None):
        """
        Encrypt a file using AES
        
        Args:
            input_filepath (str): Path to the file to encrypt
            output_filepath (str): Path to save encrypted file (optional)
            
        Returns:
            str: Path to the encrypted file
        """
        # Read the file
        with open(input_filepath, 'rb') as f:
            plaintext = f.read()
        
        # Encrypt the data
        encrypted_data = CryptoUtils.encrypt_aes(plaintext, self.shared_key)
        
        # Determine output path
        if output_filepath is None:
            filename = os.path.basename(input_filepath)
            output_filepath = os.path.join(DOCUMENTS_DIR, f"{filename}.enc")
        
        # Save encrypted file (IV + ciphertext)
        with open(output_filepath, 'wb') as f:
            f.write(encrypted_data['iv'])
            f.write(encrypted_data['ciphertext'])
        
        print(f"File encrypted successfully: {output_filepath}")
        return output_filepath
    
    def decrypt_file(self, input_filepath, output_filepath=None):
        """
        Decrypt an AES-encrypted file
        
        Args:
            input_filepath (str): Path to the encrypted file
            output_filepath (str): Path to save decrypted file (optional)
            
        Returns:
            str: Path to the decrypted file
        """
        # Read the encrypted file
        with open(input_filepath, 'rb') as f:
            iv = f.read(16)  # AES block size is 16 bytes
            ciphertext = f.read()
        
        # Decrypt the data
        plaintext = CryptoUtils.decrypt_aes(iv, ciphertext, self.shared_key)
        
        # Determine output path
        if output_filepath is None:
            filename = os.path.basename(input_filepath)
            if filename.endswith('.enc'):
                filename = filename[:-4]  # Remove .enc extension
            output_filepath = os.path.join(DOCUMENTS_DIR, f"decrypted_{filename}")
        
        # Save decrypted file
        with open(output_filepath, 'wb') as f:
            f.write(plaintext)
        
        print(f"File decrypted successfully: {output_filepath}")
        return output_filepath
    
    def get_key(self):
        """
        Get the shared AES key
        
        Returns:
            bytes: AES key
        """
        return self.shared_key
    
    def set_key(self, key):
        """
        Set a new shared AES key
        
        Args:
            key (bytes): New AES key
        """
        self.shared_key = key


class DocumentTransfer:
    """Simulates document transfer between users using symmetric encryption"""
    
    def __init__(self):
        self.shared_key = CryptoUtils.generate_aes_key()
        self.encryptor = SymmetricEncryption(self.shared_key)
    
    def send_document(self, filepath, sender_id, recipient_id):
        """
        Encrypt and 'send' a document
        
        Args:
            filepath (str): Path to the document
            sender_id (str): Sender's user ID
            recipient_id (str): Recipient's user ID
            
        Returns:
            str: Path to the encrypted document
        """
        print(f"\n[Phase 1] Sending document from {sender_id} to {recipient_id}...")
        encrypted_path = self.encryptor.encrypt_file(filepath)
        print(f"Document encrypted and ready for transfer")
        return encrypted_path
    
    def receive_document(self, encrypted_filepath, recipient_id):
        """
        Receive and decrypt a document
        
        Args:
            encrypted_filepath (str): Path to the encrypted document
            recipient_id (str): Recipient's user ID
            
        Returns:
            str: Path to the decrypted document
        """
        print(f"\n[Phase 1] {recipient_id} receiving document...")
        decrypted_path = self.encryptor.decrypt_file(encrypted_filepath)
        print(f"Document decrypted successfully")
        return decrypted_path
