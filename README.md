# Ansible Role: ShareProxy

This role deploys an FTP to SMB proxy service designed for legacy hardware that only supports unencrypted FTP. The service receives files via FTP and automatically uploads them to modern SMB shares (e.g., TrueNAS), ensuring a secure and efficient bridge for legacy scanner workflows. Multiple **targets** can be defined: each one is a separate FTP account whose uploads are forwarded to its own SMB share, so a scanner can offer several destinations by storing one FTP profile per target.

## Requirements

The role is intended for **Debian-based** systems (Debian, Ubuntu, etc.) and requires the following:
- A functional **SMB share** (e.g., TrueNAS 24) accessible from the target system.
- The system should be located within a **trusted local network** due to the unencrypted nature of the incoming FTP traffic.
- **Python 3** and its related packages (`python3-pip`, `python3-venv`) will be installed by this role if not already present.

## Role Variables

```yaml
shareproxy_proxy_dir: "/opt/shareproxy"
```
The base directory where the proxy application, its virtual environment, and configuration will be installed on the target system.

```yaml
shareproxy_proxy_user: "root"
```
The system user that will own the installation directory and run the proxy service. **root** is the default for broad compatibility, but it can be changed to a dedicated service user.

```yaml
shareproxy_proxy_group: "root"
```
The system group that will own the installation directory. Defaults to **root**.

```yaml
shareproxy_ftp_host: "0.0.0.0"
```
The IP address the FTP server will bind to. Setting this to **0.0.0.0** allows it to listen on all available network interfaces.

```yaml
shareproxy_ftp_port: 2121
```
The port number for the FTP server. It defaults to **2121** to avoid requiring root privileges for lower ports, though it can be adjusted to the standard port 21.

```yaml
shareproxy_ftp_dir: "{{ shareproxy_proxy_dir }}/temp_storage"
```
The local base directory where incoming files are temporarily stored before being uploaded. Each target gets its own subdirectory named after the target's `name`. These files are deleted immediately after a successful upload.

```yaml
shareproxy_smb_server: "smbhost.local"
```
The default hostname or IP address of the destination SMB server. This and the other `shareproxy_smb_*` variables below are **defaults** shared by all targets; any of them can be overridden per target (see `shareproxy_targets`).

```yaml
shareproxy_smb_port: 445
```
The port number for the SMB connection, defaulting to the standard **445**.

```yaml
shareproxy_smb_user: "smbuser"
```
The default username used to authenticate with the SMB server.

```yaml
shareproxy_smb_pass: "smbpass"
```
The default password for the SMB user account.

```yaml
shareproxy_smb_client_name: "ftp-proxy"
```
The NetBIOS name that the proxy service will use when identifying itself to the SMB server.

```yaml
shareproxy_smb_domain: "WORKGROUP"
```
The SMB domain or workgroup name, defaulting to **WORKGROUP**.

```yaml
shareproxy_targets:
  - name: "documents"
    ftp_user: "scanner"
    ftp_pass: "scannerpass"
    smb_share: "documents"
    smb_remote_dir: "scanned"
```
The list of upload targets. Each target is a separate FTP account on the same FTP server; files uploaded with a target's credentials are forwarded to that target's SMB share. Every target requires:
- `name`: a unique identifier (letters, digits, `_` and `-` only), also used as the local temp subdirectory name.
- `ftp_user` / `ftp_pass`: the unique FTP credentials the scanner uses for this destination.
- `smb_share`: the name of the SMB share to upload to.

Optional keys:
- `smb_remote_dir`: the directory within the share where files are placed. Defaults to the **share root**.
- `smb_server`, `smb_port`, `smb_user`, `smb_pass`, `smb_domain`, `smb_client_name`: override the corresponding global `shareproxy_smb_*` default for this target only, e.g. to use different credentials or a different server.

```yaml
shareproxy_validate_smb: true
```
When enabled, the role connects to every target's SMB share and lists its remote directory during deployment, failing the play if any target is unreachable or misconfigured. Disable it only if the SMB server is not reachable at deployment time.

## Dependencies

None

## Example Playbook

```yaml
- hosts: scanner_proxies
  roles:
    - role: shareproxy
      vars:
        shareproxy_smb_server: "192.168.1.100"
        shareproxy_smb_user: "scanner_user"
        shareproxy_smb_pass: "securepassword"
        shareproxy_targets:
          - name: "documents"
            ftp_user: "docs"
            ftp_pass: "docspass"
            smb_share: "documents"
            smb_remote_dir: "scanned"
          - name: "invoices"
            ftp_user: "invoices"
            ftp_pass: "invoicespass"
            smb_share: "accounting"
            smb_remote_dir: "incoming/invoices"
            smb_user: "accounting_user"
            smb_pass: "otherpassword"
```

## License

BSD

## Author Information

This role was created in 2026 by [Klemens Starybrat](https://github.com/klemens-st)
