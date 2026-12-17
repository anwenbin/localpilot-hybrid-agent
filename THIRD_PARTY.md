# Third-party components
LocalPilot source is MIT licensed. No model weights or Ollama binaries are included. Users supply their own model installation and must check each model license before use or redistribution. This project uses the local Ollama HTTP API. No third-party extension implementation was copied.
 
Python distribution metadata (requirements.lock): FastAPI, Pydantic, pydantic-core, annotated-doc, annotated-types, anyio, h11, idna, iniconfig, pluggy, pytest and typing-inspection use permissive licenses. HTTPX, httpcore, Starlette, psutil, Uvicorn, Click and Pygments use BSD variants. Packaging uses Apache-2.0 or BSD-2-Clause. Certifi uses MPL-2.0, typing-extensions uses PSF-2.0, opentelemetry-api uses Apache-2.0. Check colorama and the complete lock against shipped license files before redistribution.
 
Packaging uses external Node.js and @vscode/vsce. Dulwich is a development-only Git implementation. The VSIX contains project files and generated metadata only.

## 0.5.0 · 2026-12-17

ignore 7.0.5 (MIT) is bundled in vscode-extension/vendor. See ignore-license.md in that directory.
