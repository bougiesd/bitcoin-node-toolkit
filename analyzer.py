import os, requests
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
RPC_URL = os.getenv("BITCOIN_RPC_URL", "http://127.0.0.1:8332")
RPC_AUTH = (os.getenv("BITCOIN_RPC_USER", ""), os.getenv("BITCOIN_RPC_PASSWORD", ""))

def rpc_call(method, params=None):
    res = requests.post(RPC_URL, auth=RPC_AUTH, json={"jsonrpc": "1.0", "id": "btc", "method": method, "params": params or []}, timeout=30)
    res.raise_for_status()
    return res.json()["result"]

def analyze_latest_block():
    info = rpc_call("getblockchaininfo")
    block = rpc_call("getblock", [info["bestblockhash"], 2])
    block_time = datetime.fromtimestamp(block["time"]).strftime("%Y-%m-%d %H:%M:%S")
    total_btc = sum(sum(v["value"] for v in tx["vout"]) for tx in block["tx"])
    whales = [(tx["txid"], sum(v["value"] for v in tx["vout"])) for tx in block["tx"] if sum(v["value"] for v in tx["vout"]) >= 50.0]
    mempool = rpc_call("getmempoolinfo")
    fee_est = rpc_call("estimatesmartfee", [6])

    print(f"Chain: {info['chain'].upper()} | Sync: {info['blocks']:,}/{info['headers']:,} ({info['verificationprogress']*100:.2f}%)")
    print(f"Block #{block['height']:,} ({block_time}) | Txs: {len(block['tx']):,} | Volume: {total_btc:,.2f} BTC | Whales: {len(whales)}")
    print(f"Mempool: {mempool['size']:,} txs", end="")
    if "feerate" in fee_est:
        print(f" | Est Fee: {(fee_est['feerate']*100_000_000)/1000:.1f} sat/vB")
    else:
        print(" | Est Fee: Syncing...")

if __name__ == "__main__":
    analyze_latest_block()
