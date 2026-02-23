import asyncio
import json
import os

import ezkl
import numpy as np
import requests


API_KEY = os.getenv("COINGECKO_API_KEY")
COINGECKO_URL = (
    "https://api.coingecko.com/api/v3/coins/bitcoin/market_chart"
    "?vs_currency=usd&days=100&interval=daily"
)

INPUT_PATH = "input.json"
WITNESS_PATH = "witness.json"
PROOF_PATH = "proof.json"
SRS_PATH = "kzg.srs"
SETTINGS_PATH = "settings.json"
NORMALIZATION_PATH = "normalization.json"
COMPILED_CIRCUIT_PATH = "network.ezkl"
PK_PATH = "pk.key"
VK_PATH = "vk.key"


def ensure_required_files():
    required = [NORMALIZATION_PATH, SETTINGS_PATH, COMPILED_CIRCUIT_PATH, PK_PATH, VK_PATH]
    missing = [f for f in required if not os.path.exists(f)]
    if missing:
        print(f"Error: missing required files: {', '.join(missing)}")
        return False
    return True


def fetch_last_60_days():
    print("Fetching live market data (CoinGecko)...")
    headers = {"accept": "application/json"}
    if API_KEY:
        headers["x-cg-demo-api-key"] = API_KEY

    response = requests.get(COINGECKO_URL, headers=headers, timeout=10)
    data = response.json()
    if "prices" not in data:
        raise ValueError(f"API error: {data}")

    prices = [p[1] for p in data["prices"]]
    if len(prices) < 61:
        raise ValueError(f"Not enough price points from API: {len(prices)}")

    last_60_days = np.array(prices[-61:-1]).reshape(-1, 1)
    print(f"Live context price: ${prices[-1]:,.2f}")
    return last_60_days


def load_normalization():
    with open(NORMALIZATION_PATH, "r") as f:
        norm = json.load(f)
    if "mean" not in norm or "std" not in norm:
        raise ValueError("normalization.json must contain mean and std")
    return norm


def save_input_json(normalized_input):
    payload = {"input_data": [normalized_input.flatten().tolist()]}
    with open(INPUT_PATH, "w") as f:
        json.dump(payload, f)


async def ensure_srs():
    if os.path.exists(SRS_PATH):
        return
    print("Downloading public SRS (kzg.srs)...")
    ok = await ezkl.get_srs(SETTINGS_PATH, None, SRS_PATH)
    if not ok:
        raise RuntimeError("Failed to download kzg.srs")


def get_output_scale():
    with open(SETTINGS_PATH, "r") as f:
        settings = json.load(f)
    if settings.get("model_output_scales"):
        return int(settings["model_output_scales"][0])
    return int(settings.get("run_args", {}).get("input_scale", 7))


def decode_prediction(norm):
    with open(WITNESS_PATH, "r") as f:
        witness = json.load(f)

    raw_felt = witness["outputs"][0][0]
    scale = get_output_scale()
    normalized_prediction = ezkl.felt_to_float(raw_felt, scale)
    final_price = (normalized_prediction * norm["std"]) + norm["mean"]
    return final_price


def run_daily_prediction():
    if not ensure_required_files():
        return

    try:
        last_60_days = fetch_last_60_days()
        norm = load_normalization()
        normalized_input = (last_60_days - norm["mean"]) / norm["std"]
        save_input_json(normalized_input)
    except Exception as e:
        print(f"Failed preparing input: {e}")
        return

    try:
        asyncio.run(ensure_srs())
        print("Generating witness...")
        ezkl.gen_witness(INPUT_PATH, COMPILED_CIRCUIT_PATH, WITNESS_PATH, None, SRS_PATH)
        print("Generating proof...")
        ezkl.prove(WITNESS_PATH, COMPILED_CIRCUIT_PATH, PK_PATH, PROOF_PATH, SRS_PATH)
        print("Verifying proof...")
        is_valid = ezkl.verify(PROOF_PATH, SETTINGS_PATH, VK_PATH, SRS_PATH, False)
        if not is_valid:
            raise RuntimeError("proof verification returned false")
    except Exception as e:
        print(f"EZKL error: {e}")
        return

    try:
        final_price = decode_prediction(norm)
        print("=" * 40)
        print(f"Proof ready: {PROOF_PATH}")
        print(f"Prediction: ${final_price:,.2f}")
        print("=" * 40)
    except Exception as e:
        print(f"Decode error: {e}")


if __name__ == "__main__":
    run_daily_prediction()
