import os

import paramiko
import requests
from fastapi import FastAPI, HTTPException, Body

app = FastAPI()

MONGO_SERVICE_URL = "http://10.98.2.100:80"


def get_vm_details(vm_id: str):
    """
    Helper to get VM details.
    """
    try:
        response = requests.post(f"{MONGO_SERVICE_URL}/get_records", json={})
        response.raise_for_status()
        all_vms = response.json()
    except Exception as e:
        print(f"Error connecting to DB: {e}")
        return None

    for vm in all_vms:
        if vm.get('vm_id') == vm_id:
            return vm

    return None


@app.get("/download_key")
def download_key(vm_id: str):
    """
    Query Params: vm_id
    """
    # TODO Implement this function


@app.get("/list_files")
def list_files(vm_id: str, path: str):
    """
    Query Params: vm_id, path
    List files on the machine (simulated local dir).
    Must ensure path starts with /app.
    """
    if not path.startswith("/app"):
        raise HTTPException(status_code=403, detail="Access denied. Must be in /app")

    try:
        files = os.listdir(path)
        return {"files": files}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/power_off")
def power_off(vm_id: str = Body(..., embed=True)):
    """
    Expects JSON: {"vm_id": "..."}
    """
    vm = get_vm_details(vm_id)

    if not vm:
        raise HTTPException(status_code=404, detail="VM not found")

    ip = vm.get('vm_ip')

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(ip, username='root', password='password123')

        stdin, stdout, stderr = ssh.exec_command("shutdown -h now")

        return {"status": "shutdown command sent", "output": stdout.read().decode()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
