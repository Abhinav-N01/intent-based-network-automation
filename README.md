# Intent-Based Network Automation Platform

This project demonstrates a Python-based network automation platform that translates desired network intent into validated configuration changes. It automates deployment, configuration drift detection, and compliance checks across virtual FRRouting (FRR) routers using **Netmiko** and **Containerlab**.

It includes an automated verification pipeline that validates interface health and BGP neighbor state after every network change, triggering a rollback on failed validation to enable repeatable deployment workflows.

## Prerequisites

- **Docker Desktop** (or Docker Engine) running on your machine.
- **Containerlab**: Install via `bash -c "$(curl -sL https://get.containerlab.dev)"`
- **Python 3.8+**

## Setup Instructions

### 1. Build the Custom FRRouting Image
We use a custom FRR image that includes an SSH daemon to allow Netmiko to connect.

```bash
docker build -t frr-ssh:latest .
```

### 2. Install Python Dependencies
It is recommended to use a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Deploy the Network Topology
Use Containerlab to deploy the virtual routers:

```bash
sudo clab deploy -t topology.yml
```

This will spin up two FRRouting nodes connected to each other, with SSH exposed on ports `2201` and `2202`.

## Running the Automation

### Step 1: Deploy Intent
Review the `intent.yml` file to see the desired state of the network (BGP ASNs, IP addresses).
Run the deployment script to push this configuration to the routers:

```bash
python deploy.py
```

### Step 2: Verify Deployment
Run the automated verification pipeline to check interface status and BGP adjacencies:

```bash
python verify.py
```
If the verification fails (e.g., if you introduce a bad configuration in `intent.yml`), this script will automatically trigger `rollback.py` to revert the changes.

## Teardown

To stop and remove the Containerlab topology:

```bash
sudo clab destroy -t topology.yml
```
