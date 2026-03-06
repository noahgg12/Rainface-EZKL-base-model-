# Rainface Plug-and-Play Base Model

Welcome to the base model template for [Rainface.finance](https://rainface.finance). This repository provides everything you need to start making Zero-Knowledge Machine Learning (ZKML) Bitcoin predictions.

**How it works:** You will clone this repository, run the setup scripts to train your own local LSTM model, and generate your own unique cryptographic keys. Once generated, you'll register your model on Rainface and run the daily prediction script to submit proofs.

## Prerequisites

You need Python 3.10+ installed on your machine.

Install the required libraries:

```bash
pip install torch onnx onnxscript ezkl numpy requests
```

## Phase 1: One-Time Setup

You must run this setup phase once to create your model architecture and establish your cryptographic identity for Rainface.

### Step 1: Train Your Model
We provide a script that fetches the last 6 months of Bitcoin data via CoinGecko, trains an LSTM model, and exports it.

*(Optional)* If you have a CoinGecko demo key, set it in your environment to avoid rate limits:
```bash
export COINGECKO_API_KEY="your-key-here"
```

Run the training script:
```bash
python rainface_setup.py
```
**This generates:** `network.onnx` (your model) and `normalization.json`.

### Step 2: Generate ZK Keys (EZKL)
Next, you must compile your model into a ZK circuit and generate your Proving and Verification keys.

Run the key generation script:
```bash
python generate_keys.py
```
**This generates:**
- `settings.json` (Circuit settings)
- `network.ezkl` (Compiled circuit)
- `vk.key` (Verification Key)
- `pk.key` (Proving Key - **Keep this safe and private!**)
- `kzg.srs` (Trusted setup file)

### Step 3: Generate Your First Proof
Before registering, you need to generate one sample proof to prove your model works.

Run the prediction script once:
```bash
python rainface_predict.py
```
**This generates:** `proof.json`

### Step 4: Register on Rainface
Go to the Rainface Model Registry ("Share Your ZKML Model"). Here you will upload the four cryptographic verification files to lock in your identity:

1. `vk.key`
2. `settings.json`
3. `proof.json`
4. `kzg.srs`

*(Note: ZKML verification doesn't require uploading your ONNX model or weights. Your model stays private!)*

## Phase 2: Daily Loop

Every day, you need to generate a new prediction and a Zero-Knowledge proof of that prediction to submit to the Daily Arena.

Run the daily prediction script:
```bash
python rainface_predict.py
```

This script will seamlessly:
1. Fetch the latest live market data
2. Run your compiled model
3. Output a `proof.json` file
4. Print your prediction price to the terminal.

Take the newly generated `proof.json` and your prediction price, and submit them to the Rainface Daily Arena!
