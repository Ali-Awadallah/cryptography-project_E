"""
Phase 6: Graphical User Interface
User-friendly GUI for the Digital Document Signing and Verification System
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
from user_management import UserManager
from phase2_hybrid import HybridEncryption
from phase3_signatures import DigitalSignature, SignedDocumentPackage
from phase4_multisig import MultiSignature
from config import DOCUMENTS_DIR
from utils.logger import get_logger
logger = get_logger(__name__)



class DocumentSigningGUI:
    """Main GUI application"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Digital Document Signing & Verification System")
        logger.info("GUI started")
        self.root.geometry("900x700")
        self.current_user = None
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create tabs
        self.create_login_tab()
        self.create_registration_tab()
        self.create_sign_tab()
        self.create_verify_tab()
        self.create_multisig_tab()
        self.create_send_receive_tab()
        
        # Status bar
        self.status_bar = tk.Label(root, text="Not logged in", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def create_login_tab(self):
        """Create user login tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Login")
        
        # Title
        ttk.Label(tab, text="User Login", font=('Arial', 16, 'bold')).pack(pady=20)
        
        # User ID
        frame1 = ttk.Frame(tab)
        frame1.pack(pady=10)
        ttk.Label(frame1, text="User ID:").pack(side=tk.LEFT, padx=5)
        self.login_user_id = ttk.Entry(frame1, width=30)
        self.login_user_id.pack(side=tk.LEFT, padx=5)
        
        # Password (optional)
        frame2 = ttk.Frame(tab)
        frame2.pack(pady=10)
        ttk.Label(frame2, text="Password (if encrypted):").pack(side=tk.LEFT, padx=5)
        self.login_password = ttk.Entry(frame2, width=30, show='*')
        self.login_password.pack(side=tk.LEFT, padx=5)
        
        # Login button
        ttk.Button(tab, text="Login", command=self.login_user).pack(pady=20)
        
        # User list
        ttk.Label(tab, text="Registered Users:", font=('Arial', 12, 'bold')).pack(pady=10)
        self.user_listbox = tk.Listbox(tab, height=10, width=50)
        self.user_listbox.pack(pady=10)
        
        ttk.Button(tab, text="Refresh User List", command=self.refresh_user_list).pack(pady=5)
        
        self.refresh_user_list()
    
    def create_registration_tab(self):
        """Create user registration tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Register")
        
        # Title
        ttk.Label(tab, text="User Registration", font=('Arial', 16, 'bold')).pack(pady=20)
        
        # User ID
        frame1 = ttk.Frame(tab)
        frame1.pack(pady=10)
        ttk.Label(frame1, text="User ID:").pack(side=tk.LEFT, padx=5)
        self.reg_user_id = ttk.Entry(frame1, width=30)
        self.reg_user_id.pack(side=tk.LEFT, padx=5)
        
        # Name
        frame2 = ttk.Frame(tab)
        frame2.pack(pady=10)
        ttk.Label(frame2, text="Full Name:").pack(side=tk.LEFT, padx=5)
        self.reg_name = ttk.Entry(frame2, width=30)
        self.reg_name.pack(side=tk.LEFT, padx=5)
        
        # Email
        frame3 = ttk.Frame(tab)
        frame3.pack(pady=10)
        ttk.Label(frame3, text="Email:").pack(side=tk.LEFT, padx=5)
        self.reg_email = ttk.Entry(frame3, width=30)
        self.reg_email.pack(side=tk.LEFT, padx=5)
        
        # Password
        frame4 = ttk.Frame(tab)
        frame4.pack(pady=10)
        ttk.Label(frame4, text="Password (optional):").pack(side=tk.LEFT, padx=5)
        self.reg_password = ttk.Entry(frame4, width=30, show='*')
        self.reg_password.pack(side=tk.LEFT, padx=5)
        
        # Register button
        ttk.Button(tab, text="Register User", command=self.register_user).pack(pady=20)
        
        # Info
        info_text = """
        Registration generates an RSA key pair:
        - Private key: Stored securely on your device
        - Public key: Shared for verification
        
        Optional password encrypts your private key.
        """
        ttk.Label(tab, text=info_text, justify=tk.LEFT, foreground='gray').pack(pady=10)
    
    def create_sign_tab(self):
        """Create document signing tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Sign Document")
        
        # Title
        ttk.Label(tab, text="Sign a Document", font=('Arial', 16, 'bold')).pack(pady=20)
        
        # File selection
        frame1 = ttk.Frame(tab)
        frame1.pack(pady=10, fill=tk.X, padx=20)
        ttk.Label(frame1, text="Document:").pack(side=tk.LEFT, padx=5)
        self.sign_file_path = ttk.Entry(frame1, width=50)
        self.sign_file_path.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        ttk.Button(frame1, text="Browse", command=self.browse_sign_file).pack(side=tk.LEFT, padx=5)
        
        # Options
        self.sign_encrypt_var = tk.BooleanVar()
        ttk.Checkbutton(tab, text="Encrypt for recipient", variable=self.sign_encrypt_var,
                       command=self.toggle_recipient_field).pack(pady=10)
        
        # Recipient field
        self.recipient_frame = ttk.Frame(tab)
        self.recipient_frame.pack(pady=10)
        ttk.Label(self.recipient_frame, text="Recipient ID:").pack(side=tk.LEFT, padx=5)
        self.sign_recipient_id = ttk.Entry(self.recipient_frame, width=30)
        self.sign_recipient_id.pack(side=tk.LEFT, padx=5)
        self.recipient_frame.pack_forget()  # Hide initially
        
        # Sign button
        ttk.Button(tab, text="Sign Document", command=self.sign_document).pack(pady=20)
        
        # Output
        ttk.Label(tab, text="Output:", font=('Arial', 10, 'bold')).pack(pady=5)
        self.sign_output = scrolledtext.ScrolledText(tab, height=10, width=80)
        self.sign_output.pack(pady=10, padx=20)
    
    def create_verify_tab(self):
        """Create signature verification tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Verify Signature")
        
        # Title
        ttk.Label(tab, text="Verify Document Signature", font=('Arial', 16, 'bold')).pack(pady=20)
        
        # Document file
        frame1 = ttk.Frame(tab)
        frame1.pack(pady=10, fill=tk.X, padx=20)
        ttk.Label(frame1, text="Document:").pack(side=tk.LEFT, padx=5)
        self.verify_doc_path = ttk.Entry(frame1, width=50)
        self.verify_doc_path.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        ttk.Button(frame1, text="Browse", command=self.browse_verify_doc).pack(side=tk.LEFT, padx=5)
        
        # Signature file
        frame2 = ttk.Frame(tab)
        frame2.pack(pady=10, fill=tk.X, padx=20)
        ttk.Label(frame2, text="Signature:").pack(side=tk.LEFT, padx=5)
        self.verify_sig_path = ttk.Entry(frame2, width=50)
        self.verify_sig_path.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        ttk.Button(frame2, text="Browse", command=self.browse_verify_sig).pack(side=tk.LEFT, padx=5)
        
        # Verify button
        ttk.Button(tab, text="Verify Signature", command=self.verify_signature).pack(pady=20)
        
        # Output
        ttk.Label(tab, text="Verification Result:", font=('Arial', 10, 'bold')).pack(pady=5)
        self.verify_output = scrolledtext.ScrolledText(tab, height=12, width=80)
        self.verify_output.pack(pady=10, padx=20)
    
    def create_multisig_tab(self):
        """Create multi-signature tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Multi-Signature")
        
        # Title
        ttk.Label(tab, text="Multi-Signature Workflow", font=('Arial', 16, 'bold')).pack(pady=20)
        
        # Create multi-sig section
        create_frame = ttk.LabelFrame(tab, text="Create Multi-Sig Document", padding=10)
        create_frame.pack(pady=10, padx=20, fill=tk.X)
        
        frame1 = ttk.Frame(create_frame)
        frame1.pack(pady=5, fill=tk.X)
        ttk.Label(frame1, text="Document:").pack(side=tk.LEFT, padx=5)
        self.multisig_doc_path = ttk.Entry(frame1, width=40)
        self.multisig_doc_path.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        ttk.Button(frame1, text="Browse", command=self.browse_multisig_doc).pack(side=tk.LEFT, padx=5)
        
        frame2 = ttk.Frame(create_frame)
        frame2.pack(pady=5, fill=tk.X)
        ttk.Label(frame2, text="Required Signers (comma-separated):").pack(side=tk.LEFT, padx=5)
        self.multisig_signers = ttk.Entry(frame2, width=40)
        self.multisig_signers.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        ttk.Button(create_frame, text="Initialize Multi-Sig", command=self.init_multisig).pack(pady=10)
        
        # Add signature section
        add_frame = ttk.LabelFrame(tab, text="Add Signature", padding=10)
        add_frame.pack(pady=10, padx=20, fill=tk.X)
        
        frame3 = ttk.Frame(add_frame)
        frame3.pack(pady=5, fill=tk.X)
        ttk.Label(frame3, text="Multi-sig file:").pack(side=tk.LEFT, padx=5)
        self.multisig_file_path = ttk.Entry(frame3, width=40)
        self.multisig_file_path.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        ttk.Button(frame3, text="Browse", command=self.browse_multisig_file).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(add_frame, text="Add My Signature", command=self.add_signature).pack(pady=10)
        
        # Verify section
        ttk.Button(tab, text="Verify All Signatures", command=self.verify_multisig).pack(pady=10)
        
        # Output
        self.multisig_output = scrolledtext.ScrolledText(tab, height=8, width=80)
        self.multisig_output.pack(pady=10, padx=20)
    
    def create_send_receive_tab(self):
        """Create send/receive encrypted documents tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Send/Receive")
        
        # Title
        ttk.Label(tab, text="Send & Receive Encrypted Documents", font=('Arial', 16, 'bold')).pack(pady=20)
        
        # Send section
        send_frame = ttk.LabelFrame(tab, text="Send Document", padding=10)
        send_frame.pack(pady=10, padx=20, fill=tk.X)
        
        frame1 = ttk.Frame(send_frame)
        frame1.pack(pady=5, fill=tk.X)
        ttk.Label(frame1, text="Document:").pack(side=tk.LEFT, padx=5)
        self.send_doc_path = ttk.Entry(frame1, width=40)
        self.send_doc_path.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        ttk.Button(frame1, text="Browse", command=self.browse_send_doc).pack(side=tk.LEFT, padx=5)
        
        frame2 = ttk.Frame(send_frame)
        frame2.pack(pady=5, fill=tk.X)
        ttk.Label(frame2, text="Recipient ID:").pack(side=tk.LEFT, padx=5)
        self.send_recipient_id = ttk.Entry(frame2, width=40)
        self.send_recipient_id.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        ttk.Button(send_frame, text="Encrypt & Sign", command=self.send_document).pack(pady=10)
        
        # Receive section
        receive_frame = ttk.LabelFrame(tab, text="Receive Document", padding=10)
        receive_frame.pack(pady=10, padx=20, fill=tk.X)
        
        frame3 = ttk.Frame(receive_frame)
        frame3.pack(pady=5, fill=tk.X)
        ttk.Label(frame3, text="Encrypted Doc:").pack(side=tk.LEFT, padx=5)
        self.receive_enc_path = ttk.Entry(frame3, width=40)
        self.receive_enc_path.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        ttk.Button(frame3, text="Browse", command=self.browse_receive_enc).pack(side=tk.LEFT, padx=5)
        
        frame4 = ttk.Frame(receive_frame)
        frame4.pack(pady=5, fill=tk.X)
        ttk.Label(frame4, text="Key File:").pack(side=tk.LEFT, padx=5)
        self.receive_key_path = ttk.Entry(frame4, width=40)
        self.receive_key_path.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        ttk.Button(frame4, text="Browse", command=self.browse_receive_key).pack(side=tk.LEFT, padx=5)
        
        frame5 = ttk.Frame(receive_frame)
        frame5.pack(pady=5, fill=tk.X)
        ttk.Label(frame5, text="Signature:").pack(side=tk.LEFT, padx=5)
        self.receive_sig_path = ttk.Entry(frame5, width=40)
        self.receive_sig_path.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        ttk.Button(frame5, text="Browse", command=self.browse_receive_sig).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(receive_frame, text="Decrypt & Verify", command=self.receive_document).pack(pady=10)
        
        # Output
        self.send_receive_output = scrolledtext.ScrolledText(tab, height=8, width=80)
        self.send_receive_output.pack(pady=10, padx=20)
    
    # Event handlers
    def refresh_user_list(self):
        """Refresh the list of registered users"""
        self.user_listbox.delete(0, tk.END)
        users = UserManager.list_users()
        for user_id in users:
            self.user_listbox.insert(tk.END, user_id)
    
    def login_user(self):
        """Login a user"""
        user_id = self.login_user_id.get().strip()
        password = self.login_password.get().strip() or None
        
        if not user_id:
            messagebox.showerror("Error", "Please enter a user ID")
            return
        
        try:
            self.current_user = UserManager.get_user(user_id, password)
            if self.current_user:
                self.status_bar.config(text=f"Logged in as: {self.current_user.name} ({self.current_user.user_id})")
                messagebox.showinfo("Success", f"Logged in as {self.current_user.name}")
            else:
                messagebox.showerror("Error", "User not found")
        except Exception as e:
            messagebox.showerror("Error", f"Login failed: {str(e)}")
    
    def register_user(self):
        """Register a new user"""
        user_id = self.reg_user_id.get().strip()
        name = self.reg_name.get().strip()
        email = self.reg_email.get().strip()
        password = self.reg_password.get().strip() or None
        
        if not all([user_id, name, email]):
            messagebox.showerror("Error", "Please fill in all required fields")
            return
        
        try:
            UserManager.register_user(user_id, name, email, password)
            messagebox.showinfo("Success", f"User {name} registered successfully!")
            self.refresh_user_list()
            
            # Clear fields
            self.reg_user_id.delete(0, tk.END)
            self.reg_name.delete(0, tk.END)
            self.reg_email.delete(0, tk.END)
            self.reg_password.delete(0, tk.END)
        except Exception as e:
            messagebox.showerror("Error", f"Registration failed: {str(e)}")
    
    def browse_sign_file(self):
        filepath = filedialog.askopenfilename(title="Select document to sign")
        if filepath:
            self.sign_file_path.delete(0, tk.END)
            self.sign_file_path.insert(0, filepath)
    
    def toggle_recipient_field(self):
        if self.sign_encrypt_var.get():
            self.recipient_frame.pack(pady=10)
        else:
            self.recipient_frame.pack_forget()
    
    def sign_document(self):
        """Sign a document"""
        if not self.current_user:
            messagebox.showerror("Error", "Please login first")
            return
        
        filepath = self.sign_file_path.get().strip()
        if not filepath or not os.path.exists(filepath):
            messagebox.showerror("Error", "Please select a valid document")
            return
        
        try:
            self.sign_output.delete(1.0, tk.END)
            
            if self.sign_encrypt_var.get():
                recipient_id = self.sign_recipient_id.get().strip()
                if not recipient_id:
                    messagebox.showerror("Error", "Please enter recipient ID")
                    return
                
                package = SignedDocumentPackage.create_package(
                    filepath, self.current_user, recipient_id
                )
                
                output = f"Document signed and encrypted successfully!\n\n"
                output += f"Encrypted Document: {package['encrypted_document']}\n"
                output += f"Key File: {package['key_file']}\n"
                output += f"Signature File: {package['signature_file']}\n"
                output += f"Recipient: {recipient_id}\n"
            else:
                sig_info = DigitalSignature.sign_document(filepath, self.current_user)
                
                output = f"Document signed successfully!\n\n"
                output += f"Signature File: {sig_info['signature_file']}\n"
                output += f"Signer: {self.current_user.name}\n"
                output += f"Timestamp: {sig_info['metadata']['timestamp']}\n"
            
            self.sign_output.insert(1.0, output)
            messagebox.showinfo("Success", "Document signed successfully!")
            
        except Exception as e:
            messagebox.showerror("Error",f"Signing failed: {str(e)}\n\nThe file or its cryptographic data may be corrupted or has been tampered with.")
    
    def browse_verify_doc(self):
        filepath = filedialog.askopenfilename(title="Select document")
        if filepath:
            self.verify_doc_path.delete(0, tk.END)
            self.verify_doc_path.insert(0, filepath)
    
    def browse_verify_sig(self):
        filepath = filedialog.askopenfilename(title="Select signature file", 
                                             filetypes=[("Signature files", "*.sig")])
        if filepath:
            self.verify_sig_path.delete(0, tk.END)
            self.verify_sig_path.insert(0, filepath)
    
    def verify_signature(self):
        """Verify a document signature"""
        doc_path = self.verify_doc_path.get().strip()
        sig_path = self.verify_sig_path.get().strip()
        
        if not doc_path or not sig_path:
            messagebox.showerror("Error", "Please select both document and signature files")
            return
        
        try:
            self.verify_output.delete(1.0, tk.END)
            
            result = DigitalSignature.verify_signature(doc_path, sig_path)
            
            output = "="*60 + "\n"
            output += "SIGNATURE VERIFICATION RESULT\n"
            output += "="*60 + "\n\n"
            
            if result['valid']:
                output += "✓ SIGNATURE VALID\n\n"
                output += f"Signer: {result['signer_name']} ({result['signer_id']})\n"
                output += f"Signed on: {result['timestamp']}\n"
                output += f"Document Hash: {result['document_hash'][:32]}...\n"
                output += "\nDocument integrity: INTACT\n"
                output += "Signature authenticity: VERIFIED\n"
            else:
                output += "✗ SIGNATURE INVALID\n\n"
                output += f"Reason: {result.get('reason', 'Signature verification failed')}\n"
                output += f"Signer ID: {result.get('signer_id', 'Unknown')}\n"
            
            self.verify_output.insert(1.0, output)
            
        except Exception as e:
            messagebox.showerror(
    "Error",
    f"Verification failed: {str(e)}\n\nThe file may be corrupted or has been tampered with."
)    
    def browse_multisig_doc(self):
        filepath = filedialog.askopenfilename(title="Select document for multi-sig")
        if filepath:
            self.multisig_doc_path.delete(0, tk.END)
            self.multisig_doc_path.insert(0, filepath)
    
    def browse_multisig_file(self):
        filepath = filedialog.askopenfilename(title="Select multi-sig file",
                                             filetypes=[("Multi-sig files", "*.multisig")])
        if filepath:
            self.multisig_file_path.delete(0, tk.END)
            self.multisig_file_path.insert(0, filepath)
    
    def init_multisig(self):
        """Initialize multi-signature document"""
        doc_path = self.multisig_doc_path.get().strip()
        signers_str = self.multisig_signers.get().strip()
        
        if not doc_path or not signers_str:
            messagebox.showerror("Error", "Please provide document and signer list")
            return
        
        try:
            signers = [s.strip() for s in signers_str.split(',')]
            multisig_path = MultiSignature.create_multisig_document(doc_path, signers)
            
            self.multisig_output.delete(1.0, tk.END)
            output = f"Multi-signature document initialized!\n\n"
            output += f"Multi-sig file: {multisig_path}\n"
            output += f"Required signers: {', '.join(signers)}\n"
            self.multisig_output.insert(1.0, output)
            
            self.multisig_file_path.delete(0, tk.END)
            self.multisig_file_path.insert(0, multisig_path)
            
            messagebox.showinfo("Success", "Multi-sig document initialized!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Initialization failed: {str(e)}")
    
    def add_signature(self):
        """Add signature to multi-sig document"""
        if not self.current_user:
            messagebox.showerror("Error", "Please login first")
            return
        
        doc_path = self.multisig_doc_path.get().strip()
        multisig_path = self.multisig_file_path.get().strip()
        
        if not doc_path or not multisig_path:
            messagebox.showerror("Error", "Please provide document and multi-sig file")
            return
        
        try:
            result = MultiSignature.add_signature(doc_path, multisig_path, self.current_user)
            
            self.multisig_output.delete(1.0, tk.END)
            output = f"Signature added successfully!\n\n"
            output += f"Signer: {self.current_user.name}\n"
            output += f"Signatures: {result['signatures_count']}/{result['required_count']}\n"
            
            if result['completed']:
                output += "\n✓ All required signatures collected!\n"
            
            self.multisig_output.insert(1.0, output)
            messagebox.showinfo("Success", "Signature added!")
            
        except Exception as e:
            messagebox.showerror("Error",f"Failed to add signature: {str(e)}\n\nThe multi-signature package or document may be corrupted or has been tampered with.")

    def verify_multisig(self):
        """Verify multi-signature document"""
        doc_path = self.multisig_doc_path.get().strip()
        multisig_path = self.multisig_file_path.get().strip()
        
        if not doc_path or not multisig_path:
            messagebox.showerror("Error", "Please provide document and multi-sig file")
            return
        
        try:
            result = MultiSignature.verify_multisig(doc_path, multisig_path)
            
            self.multisig_output.delete(1.0, tk.END)
            output = "="*60 + "\n"
            output += "MULTI-SIGNATURE VERIFICATION\n"
            output += "="*60 + "\n\n"
            
            if result['valid']:
                output += "✓ ALL SIGNATURES VERIFIED\n\n"
            else:
                output += "✗ VERIFICATION FAILED\n\n"
            
            output += f"Document Integrity: {'INTACT' if result['document_intact'] else 'MODIFIED'}\n"
            output += f"All Required Signed: {'YES' if result['all_required_signed'] else 'NO'}\n\n"
            
            output += "Individual Signatures:\n"
            for sig in result['signature_results']:
                status = "✓" if sig['valid'] else "✗"
                output += f"  [{sig['order']}] {status} {sig['signer_name']} - {sig['timestamp']}\n"
            
            self.multisig_output.insert(1.0, output)
            
        except Exception as e:
            messagebox.showerror("Error",f"Verification failed: {str(e)}\n\nThe file may be corrupted or has been tampered with.")

    def browse_send_doc(self):
        filepath = filedialog.askopenfilename(title="Select document to send")
        if filepath:
            self.send_doc_path.delete(0, tk.END)
            self.send_doc_path.insert(0, filepath)
    
    def browse_receive_enc(self):
        filepath = filedialog.askopenfilename(title="Select encrypted document")
        if filepath:
            self.receive_enc_path.delete(0, tk.END)
            self.receive_enc_path.insert(0, filepath)
    
    def browse_receive_key(self):
        filepath = filedialog.askopenfilename(title="Select key file",
                                             filetypes=[("Key files", "*.key")])
        if filepath:
            self.receive_key_path.delete(0, tk.END)
            self.receive_key_path.insert(0, filepath)
    
    def browse_receive_sig(self):
        filepath = filedialog.askopenfilename(title="Select signature file",
                                             filetypes=[("Signature files", "*.sig")])
        if filepath:
            self.receive_sig_path.delete(0, tk.END)
            self.receive_sig_path.insert(0, filepath)
    
    def send_document(self):
        """Send encrypted and signed document"""
        if not self.current_user:
            messagebox.showerror("Error", "Please login first")
            return
        
        doc_path = self.send_doc_path.get().strip()
        recipient_id = self.send_recipient_id.get().strip()
        
        if not doc_path or not recipient_id:
            messagebox.showerror("Error", "Please provide document and recipient ID")
            return
        
        try:
            package = SignedDocumentPackage.create_package(
                doc_path, self.current_user, recipient_id
            )
            
            self.send_receive_output.delete(1.0, tk.END)
            output = "Document prepared for sending!\n\n"
            output += f"From: {self.current_user.name} ({self.current_user.user_id})\n"
            output += f"To: {recipient_id}\n\n"
            output += f"Encrypted Document: {package['encrypted_document']}\n"
            output += f"Key File: {package['key_file']}\n"
            output += f"Signature File: {package['signature_file']}\n\n"
            output += "Send these three files to the recipient.\n"
            
            self.send_receive_output.insert(1.0, output)
            messagebox.showinfo("Success", "Document encrypted and signed!")
            
        except Exception as e:
            messagebox.showerror("Error",f"Failed to prepare document: {str(e)}\n\nThis may indicate that the source file or cryptographic data is corrupted or has been tampered with.")

    
    def receive_document(self):
        """Receive and verify encrypted document"""
        if not self.current_user:
            messagebox.showerror("Error", "Please login first")
            return
        
        enc_path = self.receive_enc_path.get().strip()
        key_path = self.receive_key_path.get().strip()
        sig_path = self.receive_sig_path.get().strip()
        
        if not all([enc_path, key_path, sig_path]):
            messagebox.showerror("Error", "Please provide all three files")
            return
        
        try:
            result = SignedDocumentPackage.verify_package(
                enc_path, sig_path, encrypted=True,
                key_filepath=key_path, recipient=self.current_user
            )
            
            self.send_receive_output.delete(1.0, tk.END)
            output = "="*60 + "\n"
            output += "DOCUMENT RECEIVED AND VERIFIED\n"
            output += "="*60 + "\n\n"
            
            if result['valid']:
                output += "✓ DOCUMENT VERIFIED\n\n"
                output += f"From: {result['signer_name']} ({result['signer_id']})\n"
                output += f"To: {self.current_user.name} ({self.current_user.user_id})\n"
                output += f"Signed on: {result['timestamp']}\n\n"
                output += "Document has been decrypted and signature verified.\n"
                output += "The document is authentic and has not been tampered with.\n"
            else:
                output += "✗ VERIFICATION FAILED\n\n"
                output += f"Reason: {result.get('reason', 'Unknown')}\n"
            
            self.send_receive_output.insert(1.0, output)
            
        except Exception as e:
            messagebox.showerror("Error",f"Failed to receive document: {str(e)}\n\nThis strongly indicates that the encrypted file is corrupted or has been tampered with.")



def main():
    """Run the GUI application"""
    root = tk.Tk()
    app = DocumentSigningGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
