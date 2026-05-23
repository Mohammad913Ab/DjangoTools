"""Base email service."""

from typing import Any

from django.conf import settings

from .connection import build_connection
from .message import build_email_message

class BaseEmailService:
    """Base class for email services.

    This class serves as a foundation for email services, handling the
    configuration of SMTP connections and providing utility methods to
    construct email messages.

    Attributes:
        from_email (str): The default email address to send messages from.
        connection: The email backend connection instance created by 
            `build_connection`.

    Example:
        >>> service = BaseEmailService(
        ...     host='smtp.example.com',
        ...     port=587,
        ...     username='user@example.com',
        ...     password='securepassword'
        ... )
        >>> message = service._build_message(
        ...     subject='Hello',
        ...     body='Test email body',
        ...     to=['recipient@example.com']
        ... )
    """

    def __init__(
        self,
        host: str | None = None,
        port: int | None = None,
        username: str | None = None,
        password: str | None = None,
        use_tls: bool | None = None,
        use_ssl: bool | None = None,
        backend: str | None = None,
        from_email: str | None = None,
        timeout: int = 10,
    ) -> None:
        """Initializes the email service and establishes a connection.

        Args:
            host (str, optional): SMTP server host.
            port (int, optional): SMTP server port.
            username (str, optional): Authentication username.
            password (str, optional): Authentication password.
            use_tls (bool, optional): Whether to use TLS.
            use_ssl (bool, optional): Whether to use SSL.
            backend (str, optional): The email backend class string.
            from_email (str, optional): Default sender email. Defaults to
                `settings.DEFAULT_FROM_EMAIL`.
            timeout (int, optional): Connection timeout in seconds. Defaults to 10.
        """
        self.from_email = from_email or settings.DEFAULT_FROM_EMAIL

        self.connection = build_connection(
            host=host,
            port=port,
            username=username,
            password=password,
            use_tls=use_tls,
            use_ssl=use_ssl,
            backend=backend,
            timeout=timeout,
        )

    def _build_message(self, **kwargs: Any):
        """Constructs an email message instance.

        Args:
            **kwargs: Arbitrary keyword arguments passed to `build_email_message`.
                `from_email` defaults to `self.from_email` if not provided.

        Returns:
            An email message object initialized with the provided arguments
            and the service's connection.
        """
        kwargs.setdefault("from_email", self.from_email)
        kwargs["connection"] = self.connection
        return build_email_message(**kwargs)
