# Notesnook for StartOS

Notesnook is a private, end-to-end encrypted note-taking app.

## Features
- End-to-end encryption (E2EE)
- Self-hosted sync server
- Web client included
- Cross-platform support (connect your mobile/desktop apps)

## Setup
1. Once the service is started, click "Launch UI" to open the Notesnook Web Client.
2. Follow the on-screen instructions to create an account.
3. Your data will be synced to your own StartOS server.

## Connecting Other Devices
To connect your mobile or desktop app to your self-hosted instance:
1. Open Notesnook on your device.
2. Go to Settings > Sync.
3. Change the Sync Server URL to your StartOS `.onion` or `.local` address.

## Detailed Setup
1. **Sideloading**: Go to `System > Sideload Service` in your StartOS dashboard and upload the `notesnook.s9pk` file.
2. **Configuration**: After installation, go to the Notesnook service page and click `Configure`.
   - **Instance Name**: Give your instance a name.
   - **API Secret**: A secure secret is automatically generated, but you can change it if needed.
   - **SMTP**: Configure SMTP if you want the server to send emails (e.g., for password resets).
3. **Start**: Click `Start` to launch the service.
4. **Launch UI**: Once the health check passes, click `Launch UI` to access the Notesnook Web Client.
