from apps.core.utils.decorators import retry
"""Asynchronous email service using Celery."""

from typing import Any, Optional

from .base import BaseEmailService


class AsyncEmailService(BaseEmailService):
    """A service for sending emails asynchronously via Celery.

    This class extends :class:`BaseEmailService` to offload email dispatching
    to background tasks using Celery, ensuring the main execution flow is
    not blocked by network I/O operations.

    Example:
        >>> service = AsyncEmailService()
        >>> service.send(
        ...     subject='Welcome!',
        ...     to=['user@example.com'],
        ...     body='Thank you for signing up.'
        ... )
    """

    def send(self, *, retry_attempts: Optional[int] = 3, **kwargs: Any) -> None:
        """Dispatches an email sending task to the Celery worker.

        This method extracts the service connection configuration and the
        email details, packages them into a payload, and queues them for
        asynchronous execution.

        Args:
            - retry_attempts (int, optional): Number of times to retry 
                  the task upon failure. Defaults to 3. 
            **kwargs: Arbitrary keyword arguments representing the email
                content (e.g., subject, to, body, html, etc.) passed directly
                to the Celery task.
        Raises:
            RuntimeError: If the `send_email_task` cannot be imported,
                typically due to Celery not being configured or available.
        """
        try:
            from .tasks import send_email_task
        except Exception as exc:
            raise RuntimeError(
                "Celery is not available."
            ) from exc

        payload = {
            "service_config": {
                "from_email": self.from_email,
                "host": getattr(self.connection, "host", None),
                "port": getattr(self.connection, "port", None),
                "username": getattr(self.connection, "username", None),
                "password": getattr(self.connection, "password", None),
                "use_tls": getattr(self.connection, "use_tls", None),
                "use_ssl": getattr(self.connection, "use_ssl", None),
            },
            "email_data": kwargs,
            "retry_attempts": retry_attempts
        }

        send_email_task.delay(payload)
