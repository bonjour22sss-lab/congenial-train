# Building the Notesnook StartOS Package

To create the `.s9pk` file for StartOS, you need to have `docker` (with buildx) and the `start-sdk` installed on your development machine.

## Prerequisites

1. **Docker**: Install Docker and enable buildx.
2. **Rust & Cargo**: Required to build the Start SDK.
   ```bash
   curl https://sh.rustup.rs -sSf | sh
   source $HOME/.cargo/env
   ```
3. **Start SDK**: Build and install the SDK from the StartOS repository.
   ```bash
   git clone https://github.com/Start9Labs/start-os.git
   cd start-os
   git submodule update --init --recursive
   make sdk
   sudo cp target/x86_64-unknown-linux-gnu/release/start-sdk /usr/local/bin/ # Adjust path as needed
   start-sdk init
   ```

## Build Instructions

1. **Navigate to the wrapper directory**:
   ```bash
   cd notesnook-wrapper
   ```

2. **Run the build**:
   ```bash
   make
   ```

This will:
- Build the multi-component Docker image.
- Export it to `docker-images/x86_64.tar` (or `aarch64.tar`).
- Pack everything into `notesnook.s9pk`.

## Cross-Compilation

If you are building for a different architecture (e.g., building for Raspberry Pi on an x86 machine), ensure you have `qemu-user-static` installed and configured in Docker:
```bash
docker run --privileged --rm linuxkit/binfmt:v0.8
```
Then you can run `make` and it will attempt to build for the detected architecture, or you can manually trigger:
```bash
docker buildx build --platform linux/arm64 ...
```
and then use `start-sdk pack`.
