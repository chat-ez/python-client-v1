
import getpass
import cryptography.hazmat.primitives.asymmetric.rsa as rsa
import cryptography.hazmat.primitives.serialization as serialization

PRIVATE_KEY_PATH = "../private_key.pem"
PUBLIC_KEY_PATH = "../public_key.pem"

def get_keys():
    private_key = None
    public_key = None
    try:
        with open(PRIVATE_KEY_PATH, "rb") as f:
            private_key = serialization.load_pem_private_key(
                f.read(),
                # password=getpass.getpass("Enter passphrase for private key: ").encode()
                password="3131".encode()
            )
    except Exception as e:
        print(f"Failed to load private key: {e}")

    try:
        with open(PUBLIC_KEY_PATH   , "rb") as f:
            public_key = serialization.load_pem_public_key(f.read())
    except Exception as e:
        print(f"Failed to load public key: {e}")

    return True, private_key, public_key

def check_keys():
    # check if key files exist, if not, generate new ones
    try:
        with open(PRIVATE_KEY_PATH, "rb") as f:
            pass
        with open(PUBLIC_KEY_PATH, "rb") as f:
            pass
        return get_keys()[0]  # Return True if keys are loaded successfully
    
    except FileNotFoundError:
        print("Key files not found. Generating new RSA key pair...")
        return generate_rsa_keypair()

def generate_rsa_keypair(private_path=PRIVATE_KEY_PATH, public_path=PUBLIC_KEY_PATH):
    # Generate RSA 4096-bit key
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=4096,
    )
    public_key = private_key.public_key()

    # Ask for passphrase to encrypt private key file
    # passphrase = getpass.getpass("Passphrase to encrypt private key (leave empty for none): ").encode()
    passphrase = "3131".encode()
    if passphrase:
        encryption = serialization.BestAvailableEncryption(passphrase)
    else:
        encryption = serialization.NoEncryption()

    # Serialize private key (PEM, PKCS8)
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=encryption,
    )

    # Serialize public key (PEM, SubjectPublicKeyInfo)
    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )

    # Write to files
    with open(private_path, "wb") as f:
        f.write(private_pem)

    with open(public_path, "wb") as f:
        f.write(public_pem)

    print(f"Wrote private key -> {private_path}")
    print(f"Wrote public key  -> {public_path}")
    return True