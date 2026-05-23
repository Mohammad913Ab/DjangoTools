"""Email connection utilities."""

from typing import Optional

from django.core.mail import BaseEmailBackend, get_connection


def build_connection(
    host: Optional[str] = None,
    port: Optional[int] = None,
    username: Optional[str] = None,
    password: Optional[str] = None,
    use_tls: Optional[bool] = None,
    use_ssl: Optional[bool] = None,
    timeout: Optional[int] = 10,
    backend: Optional[str] = None,
) -> BaseEmailBackend:
    """
    Build a Django email connection.

    Args:
        host: SMTP host.
        port: SMTP port.
        username: SMTP username.
        password: SMTP password.
        use_tls: Enable TLS.
        use_ssl: Enable SSL.
        timeout: Connection timeout in seconds.
        backend: Custom email backend.

    Returns:
        Configured email backend connection.
    """
    return get_connection(
        backend=backend,
        host=host,
        port=port,
        username=username,
        password=password,
        use_tls=use_tls,
        use_ssl=use_ssl,
        timeout=timeout,
    )
