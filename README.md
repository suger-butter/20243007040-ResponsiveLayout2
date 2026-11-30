# Practical 2 · Alternative Responsive Layouts

This standalone Android app keeps the weighted LinearLayout from Practical 1. The activity always loads `R.layout.activity_main`. Android selects the XML file for the current configuration.

| Window configuration | Android resource directory | Visible arrangement |
| --- | --- | --- |
| Phone, portrait | `app/src/main/res/layout/` | Five horizontal bands. The black Android Application band has double height. |
| Phone, landscape | `app/src/main/res/layout-land/` | The titles and application label occupy the left column. The colored words and buttons occupy the wider right column. |
| Smallest width of at least 600 dp, either orientation | `app/src/main/res/layout-sw600dp/` | The headings share the top row. Below, a two-by-two word grid sits beside the application label and actions. |

The tablet variant uses the smallest-width qualifier (Option A). A wide phone in landscape still uses the phone landscape arrangement when its smallest width is below 600 dp. Every variant keeps the seven text labels and the Change and Cancel buttons from the original. Weighted dimensions use 0dp, larger-screen margins use dp, and text sizes use sp.

## Run

Open the directory containing `settings.gradle` in Android Studio. Use the Gradle wrapper and install Android SDK Platform 37.0 if prompted. Select the **app** run configuration and start an Android 8.0 or newer device. To build on Windows, run `.\gradlew.bat :app:assembleDebug` from the project root.

## Verify the alternatives

Run the app on a phone and rotate it. The colored strip moves to the right of the titles. Repeat on a tablet with a smallest width of at least 600 dp, such as Nexus 10. The four words should form a two-by-two grid in both orientations. On the tablet, the top headings also sit side by side.

The **Verify phone and tablet layouts** workflow builds the project and runs a phone and tablet emulator. Each job installs the APK, rotates the display, checks the positions of the actual views, and saves screenshots for the configurations that pass. Run results and screenshots are available under the repository's **Actions** tab after the workflow runs. To run the same checks locally on a disposable emulator with the app already installed and adb on PATH, use `python tests/check_layouts.py phone` or `python tests/check_layouts.py tablet`.
