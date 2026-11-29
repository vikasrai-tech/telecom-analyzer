"""Pre-download model weights at build time so container cold-starts are fast."""
try:
    from huggingface_hub import snapshot_download
    print("Downloading TimesFM weights...")
    snapshot_download("google/timesfm-2.5-200m-pytorch")
    print("TimesFM download complete.")
except Exception as e:
    print(f"TimesFM prefetch skipped: {e}")
