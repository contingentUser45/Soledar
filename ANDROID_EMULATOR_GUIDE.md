# Testing on an Android Virtual Device (Emulator)

Since you are on Windows, testing the actual Android APK requires two main steps:
1.  **Building the APK** (Requires Linux/WSL).
2.  **Running the Emulator** (Requires Android Studio).

## Step 1: Set up the Build Environment (WSL)

Buildozer (the tool that packages the app) runs best on Linux. On Windows, we use **WSL (Windows Subsystem for Linux)**.

1.  **Install WSL** (if you haven't already):
    *   Open PowerShell as Administrator and run: `wsl --install`
    *   Restart your computer if prompted.
    *   Open "Ubuntu" from your Start menu to set up your username/password.

2.  **Install Build Dependencies**:
    In your Ubuntu terminal, paste this command to install everything needed:
    ```bash
    sudo apt update
    sudo apt install -y git zip unzip openjdk-17-jdk python3-pip autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev
    pip3 install buildozer cython
    ```

3.  **Navigate to your Project**:
    WSL can access your Windows files. Run this in the Ubuntu terminal:
    ```bash
    cd /mnt/g/Soledar
    ```

## Step 2: Build the APK

1.  **Clean previous builds** (optional but recommended):
    ```bash
    buildozer android clean
    ```

2.  **Build the APK**:
    ```bash
    buildozer android debug
    ```
    *   *Note: The first time you run this, it will take 15-30 minutes to download the Android SDK/NDK. Subsequent builds are much faster.*

3.  **Locate the APK**:
    Once finished, the APK will be in the `bin/` folder inside your project:
    `G:\Soledar\bin\receiptscanner-0.1-debug.apk`

## Step 3: Run in Android Emulator

1.  **Install Android Studio**:
    *   Download and install [Android Studio](https://developer.android.com/studio).
    *   During installation, ensure **"Android Virtual Device"** is selected.

2.  **Create a Virtual Device**:
    *   Open Android Studio -> **More Actions** (3 dots) -> **Virtual Device Manager**.
    *   Click **Create Device**.
    *   Choose a phone (e.g., "Pixel 6") and click Next.
    *   Download a system image (e.g., "Release Name: Tiramisu" / API 33) and complete the setup.

3.  **Launch the Emulator**:
    *   Click the **Play** button in the Device Manager to start the phone.

4.  **Install Your App**:
    *   Simply **drag and drop** the `receiptscanner-0.1-debug.apk` file from your Windows folder (`G:\Soledar\bin\`) onto the emulator screen.
    *   The emulator will say "Installing APK..."
    *   Once installed, look for "Receipt Scanner" in the app drawer and launch it!

## Troubleshooting

*   **"buildozer: command not found"**: Make sure you added the python bin to your path in WSL, or just run `python3 -m buildozer android debug`.
*   **Virtualization Errors**: Ensure "Virtualization Technology" (VT-x / AMD-v) is enabled in your computer's BIOS.
