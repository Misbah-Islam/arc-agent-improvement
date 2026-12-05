# ARC-Bench submission package

Build from the repository root:

    python scripts/package_submission.py ../arc-submission.zip

The ZIP holds `src/` plus `platform_adapter.py`, which runs before ARC starts:

* enables the three improvements and the gateway settings used in local runs (existing environment variables win);
* sets the model in code, as the platform guide requires: `deepseek-flash` with thinking disabled. Local runs used `deepseek-chat` with the `x-onr-provider: deepseek` header; the platform proxy appears not to forward that header, and `deepseek-flash` is the DeepSeek name that works without it;
* moves the platform's unmodified blank scaffold aside so ARC seeds its own template, as in local runs. Without this ARC treats the scaffold as an existing application and enters evolution mode. Any output folder containing other or changed files is left untouched.

`blank_scaffold.json` stores SHA-256 hashes (line endings normalised) of the `template/` folder of the ARC-Bench Python Blank Template downloaded in December 2026.

No credentials or `.env` files are packaged. Base URL, API key and model come from the platform.
