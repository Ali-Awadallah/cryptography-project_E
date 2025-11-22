"""
User Management System
Handles user registration, key generation, and user data management
"""
import os
import json
from config import USERS_DIR, PUBLIC_KEYS_DIR, RSA_KEY_SIZE
from utils.crypto_utils import CryptoUtils
from utils.logger import get_logger

logger = get_logger(__name__)



class User:
    """Represents a user in the system"""
    
    def __init__(self, user_id, name, email):
        """
        Initialize a user
        
        Args:
            user_id (str): Unique user identifier
            name (str): User's full name
            email (str): User's email address
        """
        self.user_id = user_id
        self.name = name
        self.email = email
        self.private_key = None
        self.public_key = None
        self.user_dir = os.path.join(USERS_DIR, user_id)
        
    def generate_keys(self, password=None):
        """
        Generate RSA key pair for the user
        
        Args:
            password (str): Optional password to encrypt private key
        """
        self.private_key, self.public_key = CryptoUtils.generate_rsa_key_pair(RSA_KEY_SIZE)
        
        # Create user directory if it doesn't exist
        os.makedirs(self.user_dir, exist_ok=True)
        
        # Save private key (optionally encrypted)
        private_key_path = os.path.join(self.user_dir, "private_key.pem")
        CryptoUtils.save_private_key(self.private_key, private_key_path, password)
        
        # Save public key to user directory
        public_key_path = os.path.join(self.user_dir, "public_key.pem")
        CryptoUtils.save_public_key(self.public_key, public_key_path)
        
        # Also save public key to public directory for sharing
        public_shared_path = os.path.join(PUBLIC_KEYS_DIR, f"{self.user_id}_public.pem")
        CryptoUtils.save_public_key(self.public_key, public_shared_path)
        
        print(f"Keys generated successfully for {self.name}")
        
    def load_keys(self, password=None):
        """
        Load user's keys from storage
        
        Args:
            password (str): Optional password if private key is encrypted
        """
        private_key_path = os.path.join(self.user_dir, "private_key.pem")
        public_key_path = os.path.join(self.user_dir, "public_key.pem")
        
        if os.path.exists(private_key_path):
            self.private_key = CryptoUtils.load_private_key(private_key_path, password)
        
        if os.path.exists(public_key_path):
            self.public_key = CryptoUtils.load_public_key(public_key_path)
            
    def save_profile(self):
        """Save user profile information"""
        profile_data = {
            'user_id': self.user_id,
            'name': self.name,
            'email': self.email
        }
        
        profile_path = os.path.join(self.user_dir, "profile.json")
        with open(profile_path, 'w') as f:
            json.dump(profile_data, f, indent=4)
    
    @staticmethod
    def load_profile(user_id):
        """
        Load user profile from storage
        
        Args:
            user_id (str): User identifier
            
        Returns:
            User: User object or None if not found
        """
        user_dir = os.path.join(USERS_DIR, user_id)
        profile_path = os.path.join(user_dir, "profile.json")
        
        if not os.path.exists(profile_path):
            return None
        
        with open(profile_path, 'r') as f:
            profile_data = json.load(f)
        
        user = User(
            profile_data['user_id'],
            profile_data['name'],
            profile_data['email']
        )
        
        return user


class UserManager:
    """Manages user registration and retrieval"""
    
    @staticmethod
    def register_user(user_id, name, email, password=None):
        """
        Register a new user in the system
        
        Args:
            user_id (str): Unique user identifier
            name (str): User's full name
            email (str): User's email address
            password (str): Optional password to encrypt private key
            
        Returns:
            User: Newly registered user object
        """
        # Check if user already exists
        if UserManager.user_exists(user_id):
            raise ValueError(f"User {user_id} already exists")
        
        # Create new user
        user = User(user_id, name, email)
        user.generate_keys(password)
        user.save_profile()
        
        print(f"User {name} ({user_id}) registered successfully!")
        return user
    
    @staticmethod
    def user_exists(user_id):
        """
        Check if a user exists
        
        Args:
            user_id (str): User identifier
            
        Returns:
            bool: True if user exists, False otherwise
        """
        user_dir = os.path.join(USERS_DIR, user_id)
        return os.path.exists(user_dir)
    
    @staticmethod
    def get_user(user_id, password=None):
        """
        Retrieve an existing user
        
        Args:
            user_id (str): User identifier
            password (str): Optional password if private key is encrypted
            
        Returns:
            User: User object or None if not found
        """
        user = User.load_profile(user_id)
        if user:
            user.load_keys(password)
        return user
    
    @staticmethod
    def list_users():
        """
        List all registered users
        
        Returns:
            list: List of user IDs
        """
        if not os.path.exists(USERS_DIR):
            return []
        
        users = []
        for item in os.listdir(USERS_DIR):
            user_dir = os.path.join(USERS_DIR, item)
            if os.path.isdir(user_dir):
                users.append(item)
        
        return users
    
    @staticmethod
    def get_public_key(user_id):
        """
        Get a user's public key
        
        Args:
            user_id (str): User identifier
            
        Returns:
            RSA public key object or None
        """
        public_key_path = os.path.join(PUBLIC_KEYS_DIR, f"{user_id}_public.pem")
        
        if not os.path.exists(public_key_path):
            return None
        
        return CryptoUtils.load_public_key(public_key_path)
