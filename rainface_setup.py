import json
import os
import requests

import numpy as np
import torch
import torch.nn as nn
import torch.onnx


print("Fetching 6 Months of Bitcoin History (CoinGecko)...")

api_key = os.getenv("COINGECKO_API_KEY")
headers = {
    "accept": "application/json",
}
if api_key:
    headers["x-cg-demo-api-key"] = api_key

try:
    url = (
        "https://api.coingecko.com/api/v3/coins/bitcoin/market_chart"
        "?vs_currency=usd&days=180&interval=daily"
    )
    response = requests.get(url, headers=headers, timeout=10)
    data_json = response.json()

    if "prices" not in data_json:
        print(f"API Error: {data_json}")
        raise ValueError("CoinGecko refused the key.")

    prices = [p[1] for p in data_json["prices"]]
    print(f"Success! Downloaded {len(prices)} days of real history.")

except Exception as e:
    print(f"CRITICAL ERROR: {e}")
    print("Check your internet or try again in 5 minutes.")
    raise SystemExit(1)

data = np.array(prices).reshape(-1, 1)
mean = np.mean(data)
std = np.std(data)
normalized_data = (data - mean) / std

with open("normalization.json", "w") as f:
    json.dump({"mean": float(mean), "std": float(std)}, f)


class BitcoinLSTM(nn.Module):
    def __init__(self):
        super().__init__()
        self.lstm = nn.LSTM(input_size=1, hidden_size=50, num_layers=1, batch_first=True)
        self.final = nn.Linear(50, 1)

    def forward(self, x):
        x, _ = self.lstm(x)
        x = x[:, -1, :]
        x = self.final(x)
        return x


print("Training Model...")
model = BitcoinLSTM()
criterion = nn.MSELoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.01)

X, y = [], []
seq_length = 60
for i in range(len(normalized_data) - seq_length):
    X.append(normalized_data[i : i + seq_length])
    y.append(normalized_data[i + seq_length])

if len(X) == 0:
    print("Error: Not enough data points to train (Need > 60).")
    raise SystemExit(1)

X_tensor = torch.FloatTensor(np.array(X))
y_tensor = torch.FloatTensor(np.array(y))

model.train()
for _ in range(100):
    optimizer.zero_grad()
    outputs = model(X_tensor)
    loss = criterion(outputs, y_tensor)
    loss.backward()
    optimizer.step()

model.eval()
dummy = torch.randn(1, 60, 1)
torch.onnx.export(
    model,
    dummy,
    "network.onnx",
    input_names=["input"],
    output_names=["output"],
    opset_version=13,
    dynamo=False,
)
print("Success! Model saved as 'network.onnx'")
