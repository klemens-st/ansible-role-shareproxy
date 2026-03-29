# Ansible Role: ShareProxy

This role deploys an FTP to SMB proxy service designed for legacy hardware that only supports unencrypted FTP. The service receives files via FTP and automatically uploads them to a modern SMB share (e.g., TrueNAS), ensuring a secure and efficient bridge for legacy scanner workflows.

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
shareproxy_ftp_user: "scanner"
```
The username used by legacy scanners to authenticate with the FTP server.

```yaml
shareproxy_ftp_pass: "scannerpass"
```
The password for the FTP scanner account. It is recommended to change this from the default for better security.

```yaml
shareproxy_ftp_dir: "{{ shareproxy_proxy_dir }}/temp_storage"
```
The local directory where incoming files are temporarily stored before being uploaded to the SMB share. These files are deleted immediately after a successful upload.

```yaml
shareproxy_smb_server: "truenas.local"
```
The hostname or IP address of the destination SMB server.

```yaml
shareproxy_smb_port: 445
```
The port number for the SMB connection, defaulting to the standard **445**.

```yaml
shareproxy_smb_share: "documents"
```
The name of the share on the SMB server where files will be uploaded.

```yaml
shareproxy_smb_user: "smbuser"
```
The username required to authenticate with the SMB share.

```yaml
shareproxy_smb_pass: "smbpass"
```
The password for the SMB user account.

```yaml
shareproxy_smb_remote_dir: "scanned"
```
The specific directory within the SMB share where the files should be placed.

```yaml
shareproxy_smb_client_name: "ftp-proxy"
```
The NetBIOS name that the proxy service will use when identifying itself to the SMB server.

```yaml
shareproxy_smb_domain: "WORKGROUP"
```
The SMB domain or workgroup name, defaulting to **WORKGROUP**.

## Dependencies

None

## Example Playbook

```yaml
- hosts: scanner_proxies
  roles:
    - role: shareproxy
      vars:
        shareproxy_smb_server: "192.168.1.100"
        shareproxy_smb_share: "scans"
        shareproxy_smb_user: "scanner_user"
        shareproxy_smb_pass: "securepassword"
```

## License

BSD

## Author Information

This role was created in 2026 by [Klemens Starybrat](https://github.com/klemens-st)
