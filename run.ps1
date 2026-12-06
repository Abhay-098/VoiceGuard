$ErrorActionPreference = "Stop"
docker build -t yubi-voiceguard:local .
if ($LASTEXITCODE -ne 0) { throw "Docker build failed." }
docker run --rm -v "${PWD}/output:/app/output" yubi-voiceguard:local
if ($LASTEXITCODE -ne 0) { throw "VoiceGuard execution failed." }
