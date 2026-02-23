# Rainface EZKL Base Model

Train a local Bitcoin LSTM model, compile it with EZKL, and generate daily ZK proofs for Rainface.

## Included Files

- `rainface_setup.py`: one-time setup (train + export ONNX)
- `rainface_predict.py`: daily prediction + witness/proof generation + proof verification
- `network.onnx`: exported model
- `network.ezkl`: compiled EZKL circuit
- `settings.json`: EZKL circuit settings
- `vk.key`: EZKL verification key
- `normalization.json`: normalization stats used for inference

## Prerequisites

- Python 3.10+
- `pip install torch onnx onnxscript ezkl numpy requests`

## Optional API Key

If you have a CoinGecko demo key, set:

```bash
export COINGECKO_API_KEY="your-key-here"
```

If unset, requests are sent without the key.

## One-Time Setup

```bash
python rainface_setup.py
```

## Daily Proof Flow

`rainface_predict.py` expects these local files:

- `network.ezkl`
- `settings.json`
- `vk.key`
- `pk.key` (kept local, not committed)
- `normalization.json`

Run daily:

```bash
python rainface_predict.py
```

Outputs:

- `proof.json`
- console prediction price

## Rainface Upload Checklist

Model Registry:

- `vk.key`
- `settings.json`
- `network.onnx`
- sample `proof.json`
- `kzg.srs`

Daily Arena:

- new `proof.json`
- prediction price shown by `rainface_predict.py`
