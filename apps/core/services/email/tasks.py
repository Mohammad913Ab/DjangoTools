"""Celery tasks for email sending."""

try:
    from celery import shared_task  # type: ignore
except ImportError:
    shared_task = None


if shared_task:

    @shared_task(bind=True)
    def send_email_task(self, payload: dict) -> None:
        """Celery task to send an email asynchronously.

        This task initializes a :class:`~.sync_service.SyncEmailService` using 
        the provided configuration and attempts to dispatch the email. 
        It supports automatic retries in case of transient failures, based on 
        the configuration provided in the payload.

        Args:
            self: The Celery task instance (bound via `bind=True`).
            payload (dict): A dictionary containing:
                - service_config (dict): Configuration arguments for 
                  :class:`~.sync_service.SyncEmailService`.
                - email_data (dict): Arguments for the `send` method of 
                  the email service.
                - retry_attempts (int, optional): Number of times to retry 
                  the task upon failure. Defaults to 3.

        Raises:
            Exception: Re-raises the caught exception to trigger Celery's 
                retry mechanism if `max_retries` is not exceeded.
        """
        from .sync_service import SyncEmailService

        retry_attempts = payload.get("retry_attempts", 3)

        try:
            service = SyncEmailService(**payload["service_config"])
            service.send(**payload["email_data"])
        except Exception as exc:
            # Re-raise the exception to be handled by Celery's retry mechanism
            raise self.retry(exc=exc, max_retries=retry_attempts)
