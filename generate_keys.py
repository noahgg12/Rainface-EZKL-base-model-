import ezkl
import os
import json
import asyncio

async def main():
    settings_path = "settings.json"
    srs_path = "kzg.srs"
    onnx_path = "network.onnx"
    compiled_model_path = "network.ezkl"
    
    # 1. Generate settings
    print("Generating settings...")
    ezkl.gen_settings(onnx_path, settings_path)
    
    # Optional: read settings to verify it's valid
    with open(settings_path, 'r') as f:
        settings = json.load(f)
    print("Settings generated successfully")

    # 2. Get SRS
    print("Getting SRS...")
    await ezkl.get_srs(settings_path, None, srs_path)

    # 3. Compile circuit
    print("Compiling circuit...")
    ezkl.compile_circuit(onnx_path, compiled_model_path, settings_path)
    
    # 4. Setup (Generate vk.key and pk.key)
    print("Setting up ezkl (generating pk and vk)...")
    try:
        res = ezkl.setup(
            compiled_model_path,
            "vk.key",
            "pk.key",
            srs_path
        )
        print("Setup result:", res)
    except Exception as e:
        print(f"Failed to run setup: {e}")

if __name__ == "__main__":
    asyncio.run(main())
