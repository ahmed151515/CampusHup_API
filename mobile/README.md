# CampusHub Android Mobile App

> **Status: Active Android Client**
> The `mobile/` directory contains the native Android application for CampusHub, built with **Kotlin** and **Jetpack Compose (Material 3)**, connecting directly to the CampusHub Django REST API.

---

## Tech Stack

- **Language & UI:** Kotlin, Jetpack Compose, Material 3, Navigation Compose
- **Architecture:** Feature-modularized packages with `ViewModel` (`lifecycle-viewmodel-compose`) and Kotlin Coroutines
- **Networking & Auth:** Retrofit 2, Gson converter, OkHttp 4 (automatic JWT auth headers & logging interceptor), Jetpack DataStore Preferences (JWT token persistence)
- **Media & Documents:** Coil (`coil-compose`) for image loading, `Pdf-Viewer` (`io.github.afreakyelf:Pdf-Viewer`) for in-app course material viewing
- **Android SDK:** `minSdk = 24`, `targetSdk = 35`, `compileSdk = 35`

---

## Implemented Feature Modules

Located under `app/src/main/java/com/example/campus/`:

| Package | Responsibility |
| --- | --- |
| `account` | User profile, account details, and role-specific views |
| `ai` | AI assistant chat UI (`AiChatScreen`, `AiChatBubble`, `Floating...`) |
| `announcement` | Course and campus announcements |
| `assignment` | Assignment listing, details, and student submissions |
| `attendance` | Attendance session check-in and attendance records |
| `book` | Course books, notes, and study materials |
| `chat` | Course group messaging |
| `course` | Course catalog, enrolled courses, and course details |
| `notification` | In-app notifications |
| `quiz` | Quiz taking, timers, and submissions |
| `register` / `RegisterSubjects` | Student course registration and subject selection |
| `sheet` | Academic sheets and grade/summary views |
| `core` / `endpoints` / `navigation` | Shared Retrofit/OkHttp networking, API endpoint definitions, and Compose navigation |

---

## Building & Running

1. Open the `mobile/` folder in **Android Studio** (or use the included Gradle wrapper).
2. Ensure the CampusHub Django backend is running and update the base API URL in the app's network/endpoints configuration if testing against a local server or emulator (`10.0.2.2:8000`).
3. Build and run on an Android emulator or physical device (API 24+):

```bash
cd mobile

# Build debug APK
./gradlew assembleDebug    # Windows: gradlew.bat assembleDebug
```

See the repository root [README.md](../README.md) for the complete CampusHub platform overview.
