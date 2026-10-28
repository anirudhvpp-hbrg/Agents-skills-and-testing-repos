"""Google Antigravity (Cloud Code Assist) provider — Gemini and Claude models on a Google
account's Antigravity subscription, no API key.

The Antigravity IDE and the Gemini CLI do not use an AI Studio key: they hold a Google OAuth
grant for scope ``cloud-platform`` and call Cloud Code Assist (``cloudcode-pa``) with the same
native ``generateContent`` payload the public Gemini API takes. This profile supplies that
transport through the plugin seam (``ProviderProfile.create_client``), so nothing in core
changes: the agent loop keeps ``api_mode="chat_completions"`` and
:class:`agent.cloudcode_adapter.CloudCodeClient` speaks the OpenAI-shaped facade over it.

Login is a standard installed-app Authorization-Code + PKCE loopback flow against the public
Antigravity OAuth client (the same client id/secret the IDE ships; an installed-app secret is
not a user credential). The grant is pooled as an ordinary OAuth row, so the credential pool
rotates it with ``refresh_credential`` before expiry and after a 401.
"""

from __future__ import annotations

from typing import Any

from hermes_cli.auth_oauth_pkce_plugin import OAuthPKCEConfig, pkce_auth_handler, pkce_refresh_credential
from providers import register_provider
from providers.base import ProviderProfile

# Public installed-app OAuth client shipped by the Antigravity IDE (RFC 8252 — the "secret" is
# distributed with the app and is not a user credential).
ANTIGRAVITY_CLIENT_ID = "1071006060591-tmhssin2h21lcre235vtolojh4g403ep.apps.googleusercontent.com"
ANTIGRAVITY_CLIENT_SECRET = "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"

# Gemini CLI's own public client. Google retired the individual free tier for this client
# ("migrate to the Antigravity suite"); it now needs a Cloud project with a Code Assist
# entitlement, supplied as GEMINI_CODE_ASSIST_PROJECT.
GEMINI_CLI_CLIENT_ID = "681255809395-oo8ft2oprdrnp9e3aqf6av3hmdib135j.apps.googleusercontent.com"
GEMINI_CLI_CLIENT_SECRET = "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"

_CLOUD_PLATFORM_SCOPES = (
    "https://www.googleapis.com/auth/cloud-platform",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
    "https://www.googleapis.com/auth/cclog",
    "https://www.googleapis.com/auth/experimentsandconfigs",
)
_GEMINI_CLI_SCOPES = (
    "https://www.googleapis.com/auth/cloud-platform",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
)


def _antigravity_config() -> OAuthPKCEConfig:
    return OAuthPKCEConfig(
        client_id=ANTIGRAVITY_CLIENT_ID,
        authorize_url="https://accounts.google.com/o/oauth2/v2/auth",
        token_url="https://oauth2.googleapis.com/token",
        scopes=_CLOUD_PLATFORM_SCOPES,
        # The IDE's registered loopback callback; pin the port so the redirect URI matches it.
        redirect_port=51121,
        redirect_path="/oauth-callback",
        extra_authorize_params={"access_type": "offline", "prompt": "consent"},
        extra_token_params={"client_secret": ANTIGRAVITY_CLIENT_SECRET},
        # Google authorizes on accounts.google.com but mints tokens on oauth2.googleapis.com.
        allowed_hosts=("accounts.google.com", "oauth2.googleapis.com"),
        timeout_seconds=900.0,
        label="Google Antigravity",
    )


def _gemini_cli_config() -> OAuthPKCEConfig:
    return OAuthPKCEConfig(
        client_id=GEMINI_CLI_CLIENT_ID,
        authorize_url="https://accounts.google.com/o/oauth2/v2/auth",
        token_url="https://oauth2.googleapis.com/token",
        scopes=_GEMINI_CLI_SCOPES,
        redirect_port=8085,
        redirect_path="/oauth2callback",
        extra_authorize_params={"access_type": "offline", "prompt": "consent"},
        extra_token_params={"client_secret": GEMINI_CLI_CLIENT_SECRET},
        allowed_hosts=("accounts.google.com", "oauth2.googleapis.com"),
        timeout_seconds=900.0,
        label="Google Gemini (Gemini CLI)",
    )


class AntigravityProfile(ProviderProfile):
    """Antigravity subscription over Cloud Code Assist, on an OAuth bearer."""

    def create_client(self, **client_kwargs: Any) -> Any:
        from agent.cloudcode_adapter import ANTIGRAVITY_USER_AGENT, CLIENT_METADATA, CloudCodeClient

        return CloudCodeClient(
            access_token=str(client_kwargs.get("api_key") or ""),
            base_url=client_kwargs.get("base_url") or self.base_url,
            project=_project(),
            user_agent=ANTIGRAVITY_USER_AGENT,
            client_metadata=CLIENT_METADATA,
            default_headers=client_kwargs.get("default_headers"),
            timeout=client_kwargs.get("timeout"),
            http_client=client_kwargs.get("http_client"),
        )

    def fetch_models(self, *, api_key: str | None = None, base_url: str | None = None,
                     timeout: float = 15.0) -> list[str] | None:
        """Live model ids this grant may use (``v1internal:fetchAvailableModels``)."""
        from agent.cloudcode_adapter import list_models

        token = str(api_key or "").strip() or _pooled_token(self.name)
        if not token:
            return None
        models = list_models(access_token=token, project=_project(),
                             base_url=base_url or self.base_url, timeout=timeout)
        return models or None

    def fetch_account_usage(self, *, base_url: str | None = None, api_key: str | None = None):
        """Antigravity's own rate-limit windows (5-hour and weekly, per model family).

        ``/usage`` shows these instead of a second pane of OMP's output: the numbers come from
        ``v1internal:retrieveUserQuotaSummary`` on the same grant inference uses.
        """
        from agent.account_usage import AccountUsageSnapshot, AccountUsageWindow
        from agent.cloudcode_adapter import quota_summary

        token = str(api_key or "").strip() or _pooled_token(self.name)
        if not token:
            return None
        payload = quota_summary(access_token=token, base_url=base_url or self.base_url)
        groups = payload.get("groups") if isinstance(payload, dict) else None
        if not isinstance(groups, list) or not groups:
            return None
        windows: list[AccountUsageWindow] = []
        details: list[str] = []
        for group in groups:
            if not isinstance(group, dict):
                continue
            family = str(group.get("displayName") or "Models").strip()
            for bucket in group.get("buckets") or []:
                if not isinstance(bucket, dict):
                    continue
                remaining = bucket.get("remainingFraction")
                used = round((1.0 - float(remaining)) * 100.0, 1) if isinstance(remaining, (int, float)) else None
                period = str(bucket.get("window") or "").strip()
                label = f"{family} · {_window_label(period)}"
                reset_at = _parse_iso(bucket.get("resetTime"))
                windows.append(AccountUsageWindow(
                    label=label, used_percent=used, reset_at=reset_at, scope="model",
                    detail=str(bucket.get("description") or "").strip() or None))
            if group.get("description"):
                details.append(f"{family}: {group['description']}")
        if not windows:
            return None
        return AccountUsageSnapshot(
            provider=self.name, source="cloudcode-pa", fetched_at=_utc_now(),
            title="Antigravity limits", plan="Antigravity", windows=tuple(windows),
            details=tuple(details[:4]), raw=payload,
        )


class GeminiCLIProfile(AntigravityProfile):
    """Gemini CLI's client on Cloud Code Assist. Needs a Cloud project (see the module docstring)."""

    def create_client(self, **client_kwargs: Any) -> Any:
        from agent.cloudcode_adapter import CLIENT_METADATA, GEMINI_CLI_USER_AGENT, CloudCodeClient

        project = _project("GEMINI_CODE_ASSIST_PROJECT")
        if not project:
            raise RuntimeError(
                "gemini-cli needs a Google Cloud project with a Code Assist entitlement: set "
                "GEMINI_CODE_ASSIST_PROJECT (or use the antigravity provider, which needs none)."
            )
        return CloudCodeClient(
            access_token=str(client_kwargs.get("api_key") or ""),
            base_url=client_kwargs.get("base_url") or self.base_url,
            project=project,
            user_agent=GEMINI_CLI_USER_AGENT.format(model=client_kwargs.get("model") or "gemini-2.5-pro"),
            client_metadata=CLIENT_METADATA,
            default_headers=client_kwargs.get("default_headers"),
            timeout=client_kwargs.get("timeout"),
            http_client=client_kwargs.get("http_client"),
        )


_WINDOW_LABELS = {"5h": "5-hour", "weekly": "Weekly", "daily": "Daily", "monthly": "Monthly"}


def _window_label(period: str) -> str:
    return _WINDOW_LABELS.get(period.lower(), period.title() or "Window")


def _parse_iso(value: Any):
    from datetime import datetime, timezone

    text = str(value or "").strip()
    if not text:
        return None
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def _utc_now():
    from datetime import datetime, timezone

    return datetime.now(timezone.utc)


def _project(env_var: str = "ANTIGRAVITY_PROJECT") -> str:
    import os

    return str(os.environ.get(env_var, "")).strip()


def _pooled_token(provider: str) -> str:
    try:
        from agent.credential_pool import load_pool

        for entry in load_pool(provider).entries():
            if str(getattr(entry, "access_token", "") or "").strip():
                return str(entry.access_token)
    except Exception:
        pass
    return ""


antigravity = AntigravityProfile(
    name="antigravity",
    aliases=("google-antigravity", "agy", "antigravity-gemini"),
    display_name="Google Antigravity",
    description="Gemini and Claude models on an Antigravity subscription (Google OAuth, no API key)",
    api_mode="chat_completions",
    env_vars=(),
    base_url="https://daily-cloudcode-pa.googleapis.com",
    auth_type="oauth_external",
    supports_health_check=False,
    fallback_models=(
        "gemini-3-flash",
        "gemini-3.8-flash-high",
        "gemini-3.5-flash-low",
        "gemini-2.5-pro",
        "claude-sonnet-4-6",
    ),
    auth_handler=pkce_auth_handler(_antigravity_config()),
    refresh_credential=pkce_refresh_credential(_antigravity_config()),
)
register_provider(antigravity)

gemini_cli = GeminiCLIProfile(
    name="gemini-cli",
    aliases=("google-gemini-cli", "gemini-oauth"),
    display_name="Google Gemini (Gemini CLI)",
    description="Gemini via the Gemini CLI OAuth client (needs a Cloud project with Code Assist)",
    api_mode="chat_completions",
    env_vars=(),
    base_url="https://daily-cloudcode-pa.googleapis.com",
    auth_type="oauth_external",
    hidden=True,
    supports_health_check=False,
    fallback_models=("gemini-2.5-pro", "gemini-2.5-flash"),
    auth_handler=pkce_auth_handler(_gemini_cli_config()),
    refresh_credential=pkce_refresh_credential(_gemini_cli_config()),
)
register_provider(gemini_cli)
