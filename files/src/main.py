import argparse
import json
import logging
import os
import sys
from pyftpdlib.authorizers import DummyAuthorizer
from pyftpdlib.handlers import FTPHandler
from pyftpdlib.servers import FTPServer
from smb.SMBConnection import SMBConnection

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

DEFAULT_CONFIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "config.json")

SMB_KEYS = ("server", "port", "user", "pass", "domain", "client_name")


def load_config(path):
    with open(path) as f:
        config = json.load(f)

    smb_defaults = config.get("smb", {})
    targets = {}
    for t in config["targets"]:
        smb = {k: t.get(f"smb_{k}", smb_defaults.get(k)) for k in SMB_KEYS}
        smb["share"] = t["smb_share"]
        smb["remote_dir"] = t.get("smb_remote_dir", "")
        targets[t["ftp_user"]] = {
            "name": t["name"],
            "ftp_pass": t["ftp_pass"],
            "home": os.path.join(config["ftp"]["dir"], t["name"]),
            "smb": smb,
        }
    return config["ftp"], targets


def connect_smb(smb):
    conn = SMBConnection(smb["user"], smb["pass"], smb["client_name"], smb["server"],
                         domain=smb["domain"], use_ntlm_v2=True)
    if not conn.connect(smb["server"], int(smb["port"])):
        raise ConnectionError(f"Failed to connect to SMB server {smb['server']}")
    return conn


def upload_to_smb(local_file_path, smb):
    """
    Uploads a local file to the target's SMB share and returns True if successful.
    """
    file_name = os.path.basename(local_file_path)
    remote_path = "/".join(p for p in (smb["remote_dir"], file_name) if p)

    try:
        conn = connect_smb(smb)
        try:
            logger.info(f"Uploading {file_name} to //{smb['server']}/{smb['share']}/{remote_path}")
            with open(local_file_path, 'rb') as f:
                conn.storeFile(smb["share"], remote_path, f)
        finally:
            conn.close()
        logger.info(f"Successfully uploaded {file_name} to SMB.")
        return True

    except Exception as e:
        logger.exception(f"Error uploading to SMB: {e}")
        return False


def check_targets(targets):
    """
    Verifies that every target's share and remote directory are reachable.
    """
    ok = True
    for target in targets.values():
        smb = target["smb"]
        where = f"//{smb['server']}/{smb['share']}/{smb['remote_dir']}"
        try:
            conn = connect_smb(smb)
            try:
                conn.listPath(smb["share"], smb["remote_dir"] or "/")
            finally:
                conn.close()
            logger.info(f"Target '{target['name']}': {where} OK")
        except Exception as e:
            logger.error(f"Target '{target['name']}': {where} FAILED: {e}")
            ok = False
    return ok


class MyFTPHandler(FTPHandler):
    targets = {}

    def on_file_received(self, file_path):
        """
        Hook called after a file has been received via FTP.
        """
        target = self.targets[self.username]
        logger.info(f"File received for target '{target['name']}': {file_path}")
        if upload_to_smb(file_path, target["smb"]):
            try:
                os.remove(file_path)
                logger.info(f"Deleted local file: {file_path}")
            except Exception as e:
                logger.error(f"Failed to delete local file {file_path}: {e}")
        else:
            logger.warning(f"File {file_path} was not deleted because SMB upload failed.")


def main():
    parser = argparse.ArgumentParser(description="FTP to SMB proxy")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    parser.add_argument("--check", action="store_true", help="verify SMB targets and exit")
    args = parser.parse_args()

    ftp, targets = load_config(args.config)

    if args.check:
        sys.exit(0 if check_targets(targets) else 1)

    authorizer = DummyAuthorizer()
    for ftp_user, target in targets.items():
        os.makedirs(target["home"], exist_ok=True)
        authorizer.add_user(ftp_user, target["ftp_pass"], target["home"], perm="elradfmwMT")
        smb = target["smb"]
        logger.info(f"Target '{target['name']}': FTP user '{ftp_user}' -> "
                    f"//{smb['server']}/{smb['share']}/{smb['remote_dir']}")

    handler = MyFTPHandler
    handler.authorizer = authorizer
    handler.targets = targets
    handler.banner = "FTP-to-SMB Proxy Ready."

    server = FTPServer((ftp["host"], int(ftp["port"])), handler)
    logger.info(f"Starting FTP server on {ftp['host']}:{ftp['port']}...")
    server.serve_forever()


if __name__ == "__main__":
    main()
