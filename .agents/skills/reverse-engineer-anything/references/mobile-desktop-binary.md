# Authorized mobile, desktop and binary analysis

## Offline static inspection
- Identify artifact type, CPU architecture, build identifiers, SHA-256, imports, libraries, metadata, embedded resources, and permissions.
- Android: manifest, exported components, SDK levels, app navigation, resource layout, declared networking endpoints and data models from authorized packages.
- Desktop: executable sections, symbols if present, linked libraries, UI resources, configuration and documented plugin interfaces.
- Use JADX/apktool/Ghidra only when installed and permitted. Never treat decompiler output as original source; note uncertainty from optimization and obfuscation.

## Behavioral characterization
Use a local isolated test environment and owned test accounts. Record reproducible inputs and outputs. Do not bypass anti-tamper, licensing, authentication, or integrity checks. Stop and seek authorization for any test that would contact external infrastructure.

## Reconstruction
Implement independently authored equivalents based on verified behavior. Prefer standard libraries and open protocols. Test with synthetic data and local mocks. Report unsupported features and differences explicitly.
