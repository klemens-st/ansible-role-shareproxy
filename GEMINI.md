# ShareProxy - FTP to SMB Proxy Service

## Project Overview
This project is an **Ansible role** designed to deploy a file transfer proxy for legacy scanners that only support unencrypted FTP. The proxy acts as a bridge to modern TrueNAS 24 SMB shares.

### Problem & Solution
- **The Problem:** Old hardware (scanners) only supporting unencrypted FTP.
- **The Solution:** A proxy application that runs an FTP service, uploads received files to an SMB share, and then cleans up local temporary files.
- **Deployment Strategy:** The project is structured as a standalone Ansible role ready for Galaxy publishing, intended for automated deployment on Debian-based LXC containers.

## Key Requirements
- **Inbound:** Unencrypted FTP Server for scanner connections.
- **Outbound:** SMB Client for TrueNAS 24 uploads.
- **Automation:** Deletes local files immediately after successful SMB transfer.
- **Service Management:** Runs as a systemd service for reliability and automatic recovery.
- **Deployment:** Managed via Ansible with Fully Qualified Collection Names (FQCN) for consistency and reliability.

## Project Structure (Ansible Role Root)
- `defaults/`: Default configuration variables for the role.
- `files/src/`: The core Python source code for the proxy service.
- `files/requirements.txt`: Python dependency list for the virtual environment.
- `handlers/`: Service restart handlers triggered by configuration changes.
- `meta/`: Role metadata for Ansible Galaxy and platform support info.
- `tasks/`: Main deployment logic using `ansible.builtin` modules.
- `templates/`: Jinja2 templates for `.env` and systemd unit files.

## Core Mandates
- **Validation:** Always verify SMB connection settings and TrueNAS share permissions before deployment.
- **Reliability:** The proxy MUST NOT delete local files if the SMB upload fails.
- **Security:** Ensure the proxy is isolated within a trusted network due to the unencrypted nature of the FTP component.
- **Best Practices:** Maintain FQCN in all Ansible tasks to avoid naming collisions and ensure long-term compatibility.
