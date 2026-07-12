# Networking (Retrofit + OkHttp)

> **Android-native (Kotlin + XML/Views) supplement** to `skills/networking-api/SKILL.md`. Read the generic skill first; this file holds the Android View-system stack choices, APIs, and gotchas. Single-platform Android; UI is the Android View toolkit (XML layouts).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## The client stack

**Retrofit over OkHttp**, decoding with **kotlinx.serialization** (matches the serialization plugin
you already use — don't pull in Moshi/Gson too). Wire the converter explicitly:

```kotlin
val json = Json { ignoreUnknownKeys = true; explicitNulls = false }
Retrofit.Builder()
    .baseUrl(BuildConfig.API_BASE_URL)
    .client(okHttp)
    .addConverterFactory(json.asConverterFactory("application/json".toMediaType()))
    .build()
```

Endpoints are `suspend fun` returning the domain/DTO type directly (Retrofit maps non-2xx to
`HttpException`) — no `Call<T>`, no RxJava. Provide the `Retrofit`, `OkHttpClient`, and each API
interface as `@Singleton` Hilt bindings.

## OkHttp interceptors (order matters)

- **`HttpLoggingInterceptor`** at `BODY` — but **DEBUG-only**; guard with `if (BuildConfig.DEBUG)` so bodies/headers never log in release.
- An **auth interceptor** (`addInterceptor`) that attaches the current access token to each request; keep 401 *refresh* out of here — that belongs in an `Authenticator` (see `authentication.md`).
- Set **`connectTimeout` / `readTimeout` / `writeTimeout`** deliberately (the ~10s defaults are often too long for a foreground call); add `retryOnConnectionFailure(true)` and an explicit retry interceptor only for idempotent GETs.

## A sealed result at the ViewModel/repository boundary (why: the UI shouldn't catch exceptions)

Catch in the repository, never in the UI. Map transport + HTTP into one type the ViewModel exhausts:

```kotlin
sealed interface ApiResult<out T> { data class Ok<T>(val data: T) : ApiResult<T>; data class Err(val error: ApiError) : ApiResult<Nothing> }
sealed interface ApiError { object Network : ApiError; object Unauthorized : ApiError
    data class Http(val code: Int) : ApiError; data class Unknown(val t: Throwable) : ApiError }
```

Map `IOException` → `Network`, `HttpException` by `code()` (401 → `Unauthorized`, else `Http(code)`),
everything else → `Unknown`. Parse the server error body here into a typed message when present.

## Alternative

**Ktor client** (OkHttp/CIO engine, `ContentNegotiation` + kotlinx.serialization) is a valid
substitute — pick it if a shared config already uses it; otherwise Retrofit is the Android default.

## Anti-patterns

- Logging at `BODY` in release, or attaching an unguarded logging interceptor — leaks tokens/PII.
- Doing token refresh inside a plain interceptor (races) instead of an `Authenticator`.
- Returning raw DTOs (or `Response<T>`) to the UI and `try/catch`-ing HTTP in the ViewModel/Fragment.
- A new `OkHttpClient`/`Retrofit` per request instead of one shared singleton — kills connection pooling.

## Checklist

- [ ] Single Retrofit/OkHttp singletons; kotlinx.serialization converter wired via `.asConverterFactory`
- [ ] Logging interceptor is DEBUG-gated; connect/read/write timeouts set explicitly
- [ ] Suspend endpoints; repository returns a sealed `ApiResult`/`ApiError`, not raw DTOs/exceptions
- [ ] `IOException` and `HttpException` (by code) both mapped; server error body parsed
