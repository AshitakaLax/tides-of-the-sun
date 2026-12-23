# Android builds

| build | who makes it | signed with | where it appears |
|---|---|---|---|
| Debug APK | CI, on every pull request | a throwaway key, new each time | the run's artifact `tides-debug-apk` |
| Release APK | the release workflow, when a release is published | your release key | the release page |

Both contain `arm64-v8a` and `armeabi-v7a`, ask for no permissions, and use the package name
`io.github.ashitakalax.tidesofthesun`. That name must never change after the first public release.

## Try a pull request on a phone

1. Open the pull request, then **Checks**, then **Pull request checks**. At the bottom of the summary
   page, download `tides-debug-apk`. You must be signed in to GitHub. It is kept for 14 days.
2. Unzip it and copy `tides-debug.apk` to the phone, or download it on the phone and open the zip
   with the Files app.
3. Tap the APK. The first time, Android asks you to allow installs from that app: **Settings**,
   **Allow from this source**, then go back and tap **Install**. If Play Protect warns about an
   unknown developer, choose **More details**, then **Install anyway**.

With a cable and USB debugging, `adb install -r tides-debug.apk` does the same.

Each debug APK has a different key, so Android will not install one over another, or over a release.
Uninstall the old one first. **That deletes its saves.**

## Make the signing key, once, before the first release

Android accepts updates only if every version is signed with the same key, so do this once and back
the file up. Losing it means players must uninstall and lose their saves. It needs JDK 17 and the
GitHub CLI. In PowerShell, in a folder **outside the repo**:

```powershell
keytool -genkeypair -keystore tides-release.keystore -storetype PKCS12 -alias tides -keyalg RSA -keysize 4096 -validity 10000
$repo = "AshitakaLax/tides-of-the-sun"
[Convert]::ToBase64String([IO.File]::ReadAllBytes("$PWD\tides-release.keystore")) | gh secret set ANDROID_KEYSTORE_BASE64 --repo $repo
gh secret set ANDROID_KEYSTORE_ALIAS --repo $repo --body "tides"
gh secret set ANDROID_KEYSTORE_PASSWORD --repo $repo
```

On Linux or macOS, replace the third and fourth lines with:

```bash
base64 < tides-release.keystore | gh secret set ANDROID_KEYSTORE_BASE64 --repo AshitakaLax/tides-of-the-sun
```

Use only letters and digits in the password. The last command asks for it, so it never appears in
your history. The repo is public: never commit the keystore, and never paste the password to Claude.

`gh secret list --repo AshitakaLax/tides-of-the-sun` should then show three names.

## Publish a release

1. Merge the milestone's pull request into `main`.
2. On GitHub, **Releases**, **Draft a new release**. Make a tag on `main` such as `v0.1.0`, or
   `v0.1.0-beta.1` for a test version, and publish.
3. The **Android APK** workflow runs the tests, builds, signs and attaches
   `tides-of-the-sun-key-v0.1.0.apk` with its `.sha256` file.

The version code comes from the tag: `v1.2.3` becomes 10203. Minor and patch numbers must stay below
100, and each release needs a higher version than the last. `v0.1.0-beta.1` and `v0.1.0` have the
same code, and Android will install either over the other.

If the run stops with "Add the three ANDROID_KEYSTORE_* repository secrets", do the signing steps
above and run it again from the **Actions** page.

After it is merged, the workflow also has a **Run workflow** button, which makes a debug APK.

## Build one on your own computer

CI is the tested way. These steps are the same ones, by hand.

1. Install Godot **4.8-stable** Standard, and its export templates: **Editor**, **Manage Export
   Templates**. Do not use another version.
2. Install JDK 17 and the Android command line tools, then:

   ```bash
   sdkmanager "platform-tools" "build-tools;36.1.0" "platforms;android-36" "cmdline-tools;latest"
   ```

   Godot refuses to export unless all four are in the SDK folder.
3. In Godot, **Editor Settings**, **Export**, **Android**: set the Java SDK path and the Android SDK
   path.
4. Build:

   ```bash
   mkdir -p build
   godot --headless --path . --export-debug "Android" build/tides-debug.apk
   ```

Godot makes a debug key the first time. `build/` and key files are ignored by git.
