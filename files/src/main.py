import os
import logging
from pyftpdlib.authorizers import DummyAuthorizer
from pyftpdlib.handlers import FTPHandler
from pyftpdlib.servers import FTPServer
from smb.SMBConnection import SMBConnection
from dotenv import load_dotenv

# Load configuration from .env
load_dotenv()

# Logging setup
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Config from .env
FTP_HOST = os.getenv("FTP_HOST", "0.0.0.0")
FTP_PORT = int(os.getenv("FTP_PORT", "2121"))
FTP_USER = os.getenv("FTP_USER", "scanner")
FTP_PASS = os.getenv("FTP_PASS", "scannerpass")
FTP_DIR = os.getenv("FTP_DIR", "./temp_storage")

SMB_SERVER = os.getenv("SMB_SERVER")
SMB_PORT = int(os.getenv("SMB_PORT", "445"))
SMB_SHARE = os.getenv("SMB_SHARE")
SMB_USER = os.getenv("SMB_USER")
SMB_PASS = os.getenv("SMB_PASS")
SMB_REMOTE_DIR = os.getenv("SMB_REMOTE_DIR", "scanned")
SMB_CLIENT_NAME = os.getenv("SMB_CLIENT_NAME", "ftp-proxy")
SMB_DOMAIN = os.getenv("SMB_DOMAIN", "WORKGROUP")

def upload_to_smb(local_file_path):
    """
    Uploads a local file to the SMB share and returns True if successful.
    """
    file_name = os.path.basename(local_file_path)
    remote_path = os.path.join(SMB_REMOTE_DIR, file_name).replace("\\", "/") # Ensure forward slashes for SMB

    try:
        conn = SMBConnection(SMB_USER, SMB_PASS, SMB_CLIENT_NAME, SMB_SERVER, domain=SMB_DOMAIN, use_ntlm_v2=True)
        # We assume the SMB_SERVER is an IP address or a hostname resolvable by DNS
        # For NetBIOS resolution, it's more complex, but usually modern servers handle hostname/IP
        connected = conn.connect(SMB_SERVER, SMB_PORT)
        if not connected:
            logger.error(f"Failed to connect to SMB server {SMB_SERVER}")
            return False

        logger.info(f"Uploading {file_name} to SMB share {SMB_SHARE}/{remote_path}")
        with open(local_file_path, 'rb') as f:
            conn.storeFile(SMB_SHARE, remote_path, f)

        conn.close()
        logger.info(f"Successfully uploaded {file_name} to SMB.")
        return True

    except Exception as e:
        logger.exception(f"Error uploading to SMB: {e}")
        return False

class MyFTPHandler(FTPHandler):
    def on_file_received(self, file_path):
        """
        Hook called after a file has been received via FTP.
        """
        logger.info(f"File received: {file_path}")
        if upload_to_smb(file_path):
            try:
                os.remove(file_path)
                logger.info(f"Deleted local file: {file_path}")
            except Exception as e:
                logger.error(f"Failed to delete local file {file_path}: {e}")
        else:
            logger.warning(f"File {file_path} was not deleted because SMB upload failed.")

def main():
    if not os.path.exists(FTP_DIR):
        os.makedirs(FTP_DIR)

    authorizer = DummyAuthorizer()
    # scanner user has permissions to write files (but not necessarily read them)
    # "elradfmwMT" are common flags. For this, we need 'w' (write) and 'm' (mkdir) if scanner needs it.
    authorizer.add_user(FTP_USER, FTP_PASS, FTP_DIR, perm="elradfmwMT")

    handler = MyFTPHandler
    handler.authorizer = authorizer
    handler.banner = "FTP-to-SMB Proxy Ready."

    server = FTPServer((FTP_HOST, FTP_PORT), handler)
    logger.info(f"Starting FTP server on {FTP_HOST}:{FTP_PORT}...")
    server.serve_forever()

if __name__ == "__main__":
    main()
