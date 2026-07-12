# Authentication (OAuth2/OIDC + token storage)

> **Android-native (Kotlin + Jetpack Compose) supplement** to `skills/authentication/SKILL.md`. Read the generic skill first; this file holds the Android-specific stack choices, APIs, and gotchas. Single-platform Android — standard AndroidX/Jetpack libraries.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## OAuth2/OIDC via AppAuth + Custom Tabs (why: never a WebView)

Use **AppAuth-Android** for the Authorization Code flow with **PKCE**. AppAuth launches the system
browser through a **Chrome Custom Tab** — this shares the OS session/cookies, lets the password
manager fill, and keeps your app out of the credentials. **Never host the login page in a
`WebView`**: it defeats SSO, is phishable, and Google/most IdPs reject it. Register your redirect
URI as an `intent-filter` (an `https` App Link or a custom scheme) so the callback returns to the app.
PKCE (`code_challenge`) is mandatory for public clients — there's no client secret on device.

## Token storage at rest

Persist tokens **encrypted**, never in plain `SharedPreferences`: **EncryptedSharedPreferences**, or
**DataStore** with each value encrypted under an **Android Keystore** key (`MasterKey`, AES-GCM;
`setUserAuthenticationRequired` for the highest tier). Note maintenance status — some Jetpack
Security / secure-storage libraries have been deprecated or frozen, so **verify the
currently-recommended option at setup time** rather than assuming `security-crypto` is still it.
Clear all tokens on logout and on refresh failure.

## Single-flight 401 refresh via OkHttp `Authenticator` (why: no refresh stampede)

Attach the access token in an interceptor; handle expiry in an **`Authenticator`**, which OkHttp
invokes only on a 401. **Synchronize** so concurrent 401s trigger exactly one refresh:

```kotlin
class TokenAuthenticator(...) : Authenticator {
    private val lock = Any()
    override fun authenticate(route: Route?, response: Response): Request? = synchronized(lock) {
        val current = tokens.access()
        val fresh = if (response.request.header("Authorization") == "Bearer $current")
            runBlocking { tokens.refresh() } ?: return null  // refresh failed → give up, force re-login
        else current                                          // another thread already refreshed
        response.request.newBuilder().header("Authorization", "Bearer $fresh").build()
    }
}
```

Bail out (return `null`) after N attempts (`responseCount`) to avoid an infinite 401 loop.

## Local gating & modern sign-in

- **`BiometricPrompt`** (`androidx.biometric`) to gate app entry or a sensitive action; bind a Keystore key to the auth so the crypto only unlocks after a successful biometric.
- **Credential Manager** (`androidx.credentials`) is the current unified API for **passkeys**, password, and Sign in with Google — prefer it over the legacy One Tap / Smart Lock APIs on new work.

## Anti-patterns

- Login (or any OAuth consent) inside a `WebView`; skipping PKCE on a public client.
- Storing tokens in plain `SharedPreferences`, `BuildConfig`, or an unencrypted Room table.
- Refreshing tokens in an interceptor with no lock — every in-flight 401 fires its own refresh.
- Treating biometric success as proof of identity without binding it to a Keystore-gated key.

## Checklist

- [ ] AppAuth + PKCE via Custom Tabs; redirect URI registered; no WebView login
- [ ] Tokens encrypted (EncryptedSharedPreferences / Keystore-backed DataStore); storage lib verified current
- [ ] `Authenticator` does single-flight, synchronized refresh with an attempt cap
- [ ] `BiometricPrompt` gate where required; Credential Manager for passkeys/sign-in
