import os, subprocess, requests
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
RPC_URL = os.getenv("BITCOIN_RPC_URL", "http://127.0.0.1:8332")
RPC_AUTH = (os.getenv("BITCOIN_RPC_USER", ""), os.getenv("BITCOIN_RPC_PASSWORD", ""))
TARGET_FEE = float(os.getenv("TARGET_FEE_SAT_VB", "5.0"))

def rpc_call(method, params=None):
    res = requests.post(RPC_URL, auth=RPC_AUTH, json={"jsonrpc": "1.0", "id": "fee", "method": method, "params": params or []}, timeout=30)
    res.raise_for_status()
    return res.json()["result"]

def check_fees():
    mempool = rpc_call("getmempoolinfo")
    fee_est = rpc_call("estimatesmartfee", [6])
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Mempool: {mempool['size']:,} txs")
    if "feerate" in fee_est:
        sat_vb = (fee_est["feerate"] * 100_000_000) / 1000
        print(f"6-Block Fee: {sat_vb:.1f} sat/vB")
        if sat_vb <= TARGET_FEE:
            subprocess.run(["osascript", "-e", f'display notification "Fee is {sat_vb:.1f} sat/vB" with title "Bitcoin Low Fee Alert"'], check=False)

if __name__ == "__main__":
    check_fees()
