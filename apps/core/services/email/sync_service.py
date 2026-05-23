"""Synchronous email service."""

from typing import Any, Iterable, Optional

from .base import BaseEmailService


class SyncEmailService(BaseEmailService):
    """A service for sending emails synchronously.

    This class extends :class:`BaseEmailService` and provides a straightforward
    interface to construct and dispatch emails immediately.

    Example:
        >>> service = SyncEmailService(host='smtp.example.com')
        >>> service.send(
        ...     subject='Welcome!',
        ...     to=['user@example.com'],
        ...     body='Thank you for signing up.'
        ... )
    """

    def send(
        self,
        subject: str,
        to: Iterable[str],
        body: Optional[str] = None,
        html: Optional[str] = None,
        template: Optional[str] = None,
        context: Optional[dict[str, Any]] = None,
        cc: Optional[Iterable[str]] = None,
        bcc: Optional[Iterable[str]] = None,
        reply_to: Optional[Iterable[str]] = None,
        attachments: Optional[Iterable[Any]] = None,
    ) :
        """Constructs and sends an email message synchronously.

        Args:
            subject (str): The subject line of the email.
            to (Iterable[str]): A list of recipient email addresses.
            body (str, optional): Plain text content of the email.
            html (str, optional): HTML content of the email.
            template (str, optional): Path or name of the email template to use.
            context (dict, optional): Data to be rendered in the template.
            cc (Iterable[str], optional): List of CC recipients.
            bcc (Iterable[str], optional): List of BCC recipients.
            reply_to (Iterable[str], optional): Addresses for reply-to headers.
            attachments (Iterable[Any], optional): List of file attachments.
        """
        message = self._build_message(
            subject=subject,
            to=to,
            body=body,
            html=html,
            template=template,
            context=context,
            cc=cc,
            bcc=bcc,
            reply_to=reply_to,
            attachments=attachments,
        )
        return message.send()
