"""
Cryptographic utility functions for the Digital Document Signing System
"""
import os
import hashlib
import json
from datetime import datetime
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding as asym_padding
from cryptography.hazmat.backends import default_backend


class CryptoUtils:
    """Utility class for cryptographic operations"""
    
    @staticmethod
    def generate_aes_key(key_size=32):
        """
        Generate a random AES key
        
        Args:
            key_size (int): Key size in bytes (32 = 256 bits)
            
        Returns:
            bytes: Random AES key
        """
        return get_random_bytes(key_size)
    
    @staticmethod
    def encrypt_aes(data, key):
        """
        Encrypt data using AES-256 in CBC mode
        
        Args:
            data (bytes): Data to encrypt
            key (bytes): AES key (32 bytes)
            
        Returns:
            dict: Dictionary containing iv and ciphertext
        """
        cipher = AES.new(key, AES.MODE_CBC)
        iv = cipher.iv
        padded_data = pad(data, AES.block_size)
        ciphertext = cipher.encrypt(padded_data)
        
        return {
            'iv': iv,
            'ciphertext': ciphertext
        }
    
    @staticmethod
    def decrypt_aes(iv, ciphertext, key):
        """
        Decrypt AES-encrypted data
        
        Args:
            iv (bytes): Initialization vector
            ciphertext (bytes): Encrypted data
            key (bytes): AES key (32 bytes)
            
        Returns:
            bytes: Decrypted data
        """
        cipher = AES.new(key, AES.MODE_CBC, iv)
        padded_data = cipher.decrypt(ciphertext)
        data = unpad(padded_data, AES.block_size)
        
        return data
    
    @staticmethod
    def compute_hash(data):
        """
        Compute SHA-256 hash of data
        
        Args:
            data (bytes): Data to hash
            
        Returns:
            bytes: SHA-256 hash
        """
        hash_obj = hashlib.sha256()
        hash_obj.update(data)
        return hash_obj.digest()
    
    @staticmethod
    def generate_rsa_key_pair(key_size=2048):
        """
        Generate RSA key pair
        
        Args:
            key_size (int): Key size in bits
            
        Returns:
            tuple: (private_key, public_key) objects
        """
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=key_size,
            backend=default_backend()
        )
        public_key = private_key.public_key()
        
        return private_key, public_key
    
    @staticmethod
    def save_private_key(private_key, filepath, password=None):
        """
        Save private key to file (optionally encrypted)
        
        Args:
            private_key: RSA private key object
            filepath (str): Path to save the key
            password (str): Optional password to encrypt the key
        """
        if password:
            encryption = serialization.BestAvailableEncryption(password.encode())
        else:
            encryption = serialization.NoEncryption()
        
        pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=encryption
        )
        
        with open(filepath, 'wb') as f:
            f.write(pem)
    
    @staticmethod
    def load_private_key(filepath, password=None):
        """
        Load private key from file
        
        Args:
            filepath (str): Path to the key file
            password (str): Optional password if key is encrypted
            
        Returns:
            RSA private key object
        """
        with open(filepath, 'rb') as f:
            pem = f.read()
        
        pwd = password.encode() if password else None
        
        private_key = serialization.load_pem_private_key(
            pem,
            password=pwd,
            backend=default_backend()
        )
        
        return private_key
    
    @staticmethod
    def save_public_key(public_key, filepath):
        """
        Save public key to file
        
        Args:
            public_key: RSA public key object
            filepath (str): Path to save the key
        """
        pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        
        with open(filepath, 'wb') as f:
            f.write(pem)
    
    @staticmethod
    def load_public_key(filepath):
        """
        Load public key from file
        
        Args:
            filepath (str): Path to the key file
            
        Returns:
            RSA public key object
        """
        with open(filepath, 'rb') as f:
            pem = f.read()
        
        public_key = serialization.load_pem_public_key(
            pem,
            backend=default_backend()
        )
        
        return public_key
    
    @staticmethod
    def rsa_encrypt(data, public_key):
        """
        Encrypt data using RSA public key
        
        Args:
            data (bytes): Data to encrypt (max ~190 bytes for 2048-bit key)
            public_key: RSA public key object
            
        Returns:
            bytes: Encrypted data
        """
        ciphertext = public_key.encrypt(
            data,
            asym_padding.OAEP(
                mgf=asym_padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        
        return ciphertext
    
    @staticmethod
    def rsa_decrypt(ciphertext, private_key):
        """
        Decrypt data using RSA private key
        
        Args:
            ciphertext (bytes): Encrypted data
            private_key: RSA private key object
            
        Returns:
            bytes: Decrypted data
        """
        plaintext = private_key.decrypt(
            ciphertext,
            asym_padding.OAEP(
                mgf=asym_padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        
        return plaintext
    
    @staticmethod
    def sign_data(data_hash, private_key):
        """
        Sign a hash using RSA private key
        
        Args:
            data_hash (bytes): Hash of the data to sign
            private_key: RSA private key object
            
        Returns:
            bytes: Digital signature
        """
        signature = private_key.sign(
            data_hash,
            asym_padding.PSS(
                mgf=asym_padding.MGF1(hashes.SHA256()),
                salt_length=asym_padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        
        return signature
    
    @staticmethod
    def verify_signature(data_hash, signature, public_key):
        """
        Verify a signature using RSA public key
        
        Args:
            data_hash (bytes): Hash of the original data
            signature (bytes): Digital signature
            public_key: RSA public key object
            
        Returns:
            bool: True if signature is valid, False otherwise
        """
        try:
            public_key.verify(
                signature,
                data_hash,
                asym_padding.PSS(
                    mgf=asym_padding.MGF1(hashes.SHA256()),
                    salt_length=asym_padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except Exception:
            return False
    
    @staticmethod
    def create_metadata(signer_id, document_hash, timestamp=None):
        """
        Create metadata dictionary for a signed document
        
        Args:
            signer_id (str): ID of the signer
            document_hash (bytes): Hash of the document
            timestamp (str): Optional timestamp (defaults to current time)
            
        Returns:
            dict: Metadata dictionary
        """
        if timestamp is None:
            timestamp = datetime.now().isoformat()
        
        return {
            'signer_id': signer_id,
            'document_hash': document_hash.hex(),
            'timestamp': timestamp,
            'algorithm': 'SHA-256'
        }
