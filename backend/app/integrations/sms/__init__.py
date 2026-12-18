from typing import Protocol

from app.core.config import Settings


class SmsProvider(Protocol):
    """Interface for sending OTP SMS messages."""

    def send_otp(self, phone: str, code: str) -> None:
        """Deliver a one-time login code to the target phone number."""


class ConsoleSmsProvider:
    """Local development SMS provider that prints OTPs to the terminal."""

    def send_otp(self, phone: str, code: str) -> None:
        print(f"[DEV SMS] OTP for {phone}: {code}")


def get_sms_provider(settings: Settings) -> SmsProvider:
    """Create the configured SMS provider while blocking console mode in production."""
    provider_name = settings.sms_provider.strip().lower()
    env_name = settings.environment.strip().lower()

    if provider_name == "console":
        if env_name == "production":
            raise RuntimeError("Console SMS provider is disabled in production.")
        return ConsoleSmsProvider()

    raise ValueError(f"Unsupported SMS provider: {settings.sms_provider}")
