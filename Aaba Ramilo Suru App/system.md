# ARS (Aaba Ramilo Suru) — System Architecture

## Overview

ARS (Aaba Ramilo Suru) is a **client-side only** Flutter application — a short-video social platform. There is no admin panel. All screens and features are user-facing only.

---

## Tech Stack

| Layer        | Technology                          |
|--------------|-------------------------------------|
| Framework    | Flutter ≥ 3.10 / Dart ≥ 3.0        |
| UI           | Custom widgets + Google Fonts (Inter)|
| Responsive   | `sizer` package                     |
| Networking   | `dio` ^5.7.0                        |
| Caching      | `cached_network_image` ^3.3.1       |
| Storage      | `shared_preferences` ^2.2.2         |
| Charts       | `fl_chart` ^0.65.0                  |
| Auth         | Mock auth + API-based JWT auth       |

---

## Project Structure

```
lib/
├── main.dart                        # App entry point
├── core/
│   └── app_export.dart              # Barrel exports (theme, routes, widgets)
├── theme/
│   └── app_theme.dart               # Colors, gradients, text styles
├── routes/
│   └── app_routes.dart              # Named route definitions
├── models/
│   ├── user_model.dart
│   ├── video_model.dart
│   ├── comment_model.dart
│   └── notification_model.dart
├── services/
│   ├── api_service.dart             # Central API facade (client-only)
│   ├── auth_service.dart            # Auth state management
│   ├── mock_auth_service.dart       # Mock auth for dev/preview
│   ├── supabase_service.dart        # ARS backend service stub
│   ├── draft_service.dart           # Local draft persistence
│   ├── wake_lock_service.dart       # Screen wake lock
│   └── api/
│       ├── auth_api.dart            # Auth endpoints
│       ├── user_api.dart            # User endpoints
│       ├── video_api.dart           # Video endpoints
│       ├── content_api.dart         # Content/discovery endpoints
│       └── coins_api.dart           # Coins/gifts endpoints
├── widgets/
│   ├── app_shell.dart               # Main scaffold with bottom nav
│   ├── app_navigation.dart          # Floating nav bar widget
│   ├── auth_modal_widget.dart       # Auth prompt modal
│   ├── custom_icon_widget.dart      # Icon wrapper
│   ├── custom_image_widget.dart     # Image wrapper with fallback
│   ├── custom_error_widget.dart     # Error state widget
│   ├── status_badge_widget.dart     # Status badge
│   ├── nav/
│   │   └── nav_bar_widgets.dart     # Nav bar item widgets
│   └── auth/
│       └── auth_form_widgets.dart   # Reusable auth form fields
└── presentation/
    ├── splash_screen/               # App launch screen
    ├── auth/                        # Login, Register, ForgotPassword, UsernameSetup
    ├── feed_screen/                 # For You / Following feed
    ├── discover_screen/             # Search & trending
    ├── inbox_screen/                # Notifications & messages
    ├── profile_screen/              # User profile & stats
    ├── upload_screen/               # Video upload (web + mobile)
    ├── video_detail/                # Full video player view
    ├── post_details/                # Post detail view
    ├── settings_screen/             # All settings sub-screens
    ├── coins_screen/                # Coins purchase & gifting
    ├── drafts_screen/               # Saved draft videos
    └── video/                       # Share sheet, comments sheet
```

---

## Navigation & Routing

- Entry: `SplashScreen` → `AppShell`
- `AppShell` hosts a 5-tab bottom nav: **Feed · Discover · Upload · Inbox · Profile**
- Upload tab (index 2) pushes `/upload-screen` as a named route
- Auth-gated tabs (Upload, Inbox, Profile) show `AuthModal` if user is not logged in
- All routes defined in `AppRoutes` as named string constants

### Route Table

| Route            | Screen               |
|------------------|----------------------|
| `/`              | SplashScreen         |
| `/app-shell`     | AppShell             |
| `/login`         | LoginScreen          |
| `/register`      | RegisterScreen       |
| `/username-setup`| UsernameSetupScreen  |
| `/forgot-password`| ForgotPasswordScreen|
| `/upload-screen` | UploadScreen         |
| `/coins`         | CoinsScreen          |

---

## API Layer

`ApiService` is a singleton facade that delegates to sub-API classes:

- `AuthApi` — login, register, token refresh, Google auth
- `UserApi` — profile, follow/unfollow, block, search
- `VideoApi` — feed, upload, like, comment, save, share
- `ContentApi` — hashtags, sounds, notifications, discover
- `CoinsApi` — packages, transactions, gifting

Auth tokens are stored in `SharedPreferences` and injected via `_AuthInterceptor` on every request. Token refresh is automatic on 401 responses.

---

## Auth Flow

1. App starts → `SplashScreen` checks auth state
2. If logged in → navigate to `AppShell`
3. If not → stay on splash / show login prompt
4. `AuthService` wraps `MockAuthService` for preview; real auth uses `ApiService`
5. `AuthModal` is shown inline (no full-screen redirect) for gated actions

---

## State Management

- **No external state manager** — uses `StatefulWidget` + `setState`
- `AppShell` manages tab index and nav bar visibility
- Screens manage their own local state
- `AuthService` is a singleton for global auth state

---

## Design System

- **Font**: Inter (via `google_fonts`)
- **Background**: `#0A0A0A` (near-black)
- **Primary**: Gradient (`#FF006E` → `#FF4D00`)
- **Inactive**: `#666666`
- **Responsive sizing**: `sizer` package (`.h`, `.w`, `.sp` only)
- **Border radius**: Fixed `double` values (e.g. `BorderRadius.circular(12.0)`)
- **Images**: Network images via `CachedNetworkImage`

---

## Code Rules

### ⚠️ 300-Line Rule
**Every Dart file in `lib/` MUST stay under 300 lines.**

- If a file exceeds 300 lines, split it into smaller files
- Extract widgets into separate files under a `widgets/` subfolder
- Extract helper functions into a `utils/` or `helpers/` file
- Each file should have a single, clear responsibility

### Other Rules

- **No admin code** — this is a client-side app only. No admin panel, no admin API calls.
- **No hardcoded API keys** — always use `String.fromEnvironment('KEY_NAME')`
- **No Firebase packages** — use ARS backend or local alternatives
- **Relative imports only** for internal files (`../../services/api_service.dart`)
- **Package imports** only for external dependencies (`package:dio/dio.dart`)
- **No asset folders** beyond what's already in `pubspec.yaml`
- **No `.md` documentation files** other than this `system.md`
- **Use `sizer` extensions** `.h`, `.w`, `.sp` only — never `.r` or `.dp`
- **Max font size**: `20.sp` — Max container height: `35.h`
- **Always use `TextOverflow.ellipsis`** on text that may overflow

---

## Environment Variables

| Variable               | Purpose                        |
|------------------------|--------------------------------|
| `API_BASE_URL`         | Backend REST API base URL      |
| `GOOGLE_WEB_CLIENT_ID` | Google OAuth client ID         |

All accessed via `String.fromEnvironment('VAR_NAME')`.

---

## What This App Is NOT

- ❌ Not an admin panel
- ❌ Not a server-side app
- ❌ Not a CMS or dashboard
- ✅ A client-side short-video social app for end users only (ARS — Aaba Ramilo Suru)
