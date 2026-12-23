# Android TV and phones

MediaVault connects to SMB, HTTPS WebDAV, and Jellyfin libraries. The same APK
supports TV remotes and phone touch navigation. The 1.5.0 build 7 feature branch
adds local NFO/XML details and artwork, personal collections, automatic movie
series, and movie-version grouping alongside browsing, search, playback and photos.
Local metadata works without an online key. See the [organization guide](MEDIA-GUIDE.md#use-local-artwork-and-details).

Optional **Household profiles** in Settings add an Admin PIN, allowed folders,
US movie/series rating limits and separate viewing history for each person.
New viewers start with no folder access. See the
[household setup guide](MEDIA-GUIDE.md#use-household-profiles) before enabling them.

## Build and install

Install JDK 17 or later, Android SDK Platform 36, and Build-Tools 35.0.0. Set
`JAVA_HOME` and `ANDROID_HOME` for your installation. From the repository root
in PowerShell:

```powershell
Set-Location android
.\gradlew.bat :core:test :app:testDebugUnitTest :app:lintDebug :app:assembleDebug
```

The APK is `android/app/build/outputs/apk/debug/app-debug.apk`, relative to the
repository root. Alternatively, download and unzip the
`cinevault-androidtv-debug` artifact from the **Android TV** GitHub Actions workflow.

Connect an Android phone, Android TV, or emulator running Android 8.0/API 26 or later.
Enable debugging and accept the connection prompt. With Android SDK
Platform-Tools available, run from the repository root:

```powershell
adb devices
adb install -r android/app/build/outputs/apk/debug/app-debug.apk
```

For a downloaded artifact, replace the APK path with its extracted location.
Open MediaVault from the phone or TV launcher. The device or emulator must be able to reach
the NAS; enter its hostname or LAN address, not `localhost`.

## Connect a NAS

Open **Home → Find my NAS** or **Sources → Add NAS Source**. The app searches
for SMB services advertised through Bonjour/mDNS. Selecting a
device fills its address and port and tries to list shared folders as a guest.
If sign-in is required, enter your NAS username and password in the sign-in fields and
choose **Connect**. Choose a share, browse to your media folder, then
select **Use this folder & scan**. Subfolders are included in the scan.

If discovery returns no devices, choose **Enter NAS address** and provide the
NAS hostname or LAN address (not `localhost`). Port 445 is the SMB default.
**Enter shared folder** supports NAS accounts that can access a known share but cannot
list all shares. Existing sources retain the manual editor and connection test.

Discovery requires the NAS to advertise `_smb._tcp` and the network to carry
those announcements. An emulator can reach the NAS by address while discovery
returns nothing; it uses a virtual network. This is not evidence that the NAS
is offline. A physical TV must also share a reachable network with the NAS.

Credentials stay in memory during setup and are saved encrypted only when you
save the source. Do not include passwords in issue reports or screenshots.

Keep photos in folders such as `Media/Photos/Family Trip`, include their parent
in the source, and scan again. Open **Photos** to choose a folder album and a
thumbnail, then use **Previous**, **Next**, and **Back** in the viewer. See the
[photo guide](MEDIA-GUIDE.md#browse-photo-albums) for formats and loading help.

TV remote/keyboard navigation uses arrows and Enter. Buttons, tabs, and movie
cards also support pointer taps. For mouse testing, the TV emulator must expose
a touch screen; a `no-touch` virtual device will not forward taps to the app.

## First playback test

Use a small share containing media supported by the target device. An H.264/AAC
MP4 is a useful starting point.

1. Scan the source and confirm the expected movies appear.
2. Using only the TV remote, visit the library, search, sources, and movie
   details. Check that actions are reachable and focus remains visible.
3. Play a movie, pause, and seek backward and forward. The seek steps are
   10 seconds backward and 30 seconds forward. The first Back press hides
   visible player controls; the next exits playback.
4. Return to movie details and check Resume and Start Over. Progress is saved
   every 10 seconds while playing and when pausing or exiting. Confirm the
   watched state updates after playback passes 92% of the duration.
5. Try a wrong source password and an unavailable NAS. Check that failures are
   visible and that the app works again after restoring access.
6. Test a title edit, a TMDB match using your own TMDB API key, and a progress
   reset. Rescan and inspect the resulting library state.

Playback candidates are MP4, M4V, MOV, MKV, WebM, AVI, TS, MPG, MPEG, and FLV;
audio candidates are MP3, M4A, AAC, FLAC, WAV, Ogg, and Opus. The device must
also support the contained codecs. WMV, ISO, M2TS, WMA, and AIFF/AIF can appear
in the library but do not offer Play controls in this Android build.

The pinned Media3 1.8.0 TS extractor requires standard 188-byte packets.
Scanning recognizes transport streams, rejects TypeScript source and `.d.ts`
declarations, and skips `node_modules`. Playback checks legacy `.ts` entries
again before opening the player. See the audited format references and
platform comparison in [the media guide](MEDIA-GUIDE.md#check-the-scan-and-playback).

Report failures with the device model, Android version, app commit, NAS type,
container/codecs, exact action, and displayed error. Remove credentials and
private media names from diagnostics.

## Release bundles

Android phone, TV and Fire OS release APKs and bundles run R8 before signing.
Debug builds retain their original names. The release rules preserve dynamic SMB
and cryptography providers. CI checks application class definitions inside both
packages against the R8 mapping before uploading the unsigned bundle.
Archive `android/app/build/outputs/mapping/release/mapping.txt` privately with
each shipped version for crash retracing. Do not publish the mapping separately.
Verify NAS login, library access and playback on a disposable device with the
minified APK before distribution.


From `android`, create an unsigned Android App Bundle:

```powershell
.\gradlew.bat :app:bundleRelease
```

The output is `android/app/build/outputs/bundle/release/app-release.aab`.
The original AAB embeds the mapping. Android CI removes it from a separate unsigned copy and uploads that copy as `cinevault-androidtv-community-unsigned`.
An unsigned bundle is not ready for Google Play distribution.

For a signed bundle, securely configure these environment variables:

- `CINEVAULT_KEYSTORE_PATH` (prefer an absolute path; relative paths use `android/app`)
- `CINEVAULT_STORE_PASSWORD`
- `CINEVAULT_KEY_ALIAS`
- `CINEVAULT_KEY_PASSWORD`

Then explicitly enable signing:

```powershell
.\gradlew.bat :app:bundleRelease -Pcinevault.releaseSigning=true
```

Keep the keystore and passwords outside the repository. Requested signing fails
when its required configuration is missing. Environment variables alone never
enable signing. Building a signed bundle does not upload it to Google Play or
enable billing.

## Validation and remaining work

The previously validated development baseline passes 67 JVM tests (38 core and
29 app). NAS setup adds two share-filter tests. Debug and release lint report
no errors and three existing warnings: `VectorRaster`, `DataExtractionRules`,
and `ObsoleteSdkInt`.

The **Android TV** workflow also runs an Android TV API 36 emulator with a
synthetic SMB share. Its runtime suite covers app launch, remote navigation,
Watchlist and saved filters, database upgrades, encrypted credentials, and video
playback and seeking over SMB. Check the workflow result for the revision being
installed; builds and JVM tests alone do not validate these runtime behaviors.
See [TESTING.md](TESTING.md) for coverage and local emulator instructions.

The local Windows API 36 TV emulator installs and launches the NAS setup build.
Direct TCP access to a real NAS on port 445 succeeds. The NAS advertises SMB to
Windows, but its announcements do not reach this emulator's discovery search;
use manual address entry for this setup. Live pointer testing was interrupted.
Authenticated setup, physical-TV navigation, real-NAS playback, discovery on
physical hardware, and device-specific codec compatibility still need testing.

Google Play billing and the commercial trial policy are not implemented for
Android. Google Play account/product setup, internal testing, and store
submission also remain pending. Community and debug builds do not enforce the
commercial trial or purchase rules.
