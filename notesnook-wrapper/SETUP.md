# Setting up Notesnook on StartOS

1. **Build the Package**: Follow the instructions in `BUILD.md` to create `notesnook.s9pk`.
2. **Sideload**:
   - Open your StartOS dashboard.
   - Navigate to `System`.
   - Select `Sideload Service`.
   - Upload the `notesnook.s9pk` file.
3. **Configure**:
   - Once installed, open the `Notesnook` service.
   - Click on `Configure`.
   - Set your preferred `Instance Name`.
   - (Optional) Configure `SMTP` for email functionality.
   - Click `Save`.
4. **Start Service**:
   - Click `Start` on the service page.
   - Wait for the health checks to turn green.
5. **Access Notesnook**:
   - Click `Launch UI`.
   - Create your account and start using Notesnook!
6. **Connect Clients**:
   - In your mobile or desktop app, go to `Settings > Sync`.
   - Enter your StartOS URL (found in the `Interfaces` section of the service page).
