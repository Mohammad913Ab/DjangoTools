"""Decorator functions for retry logic and common patterns."""

import time
import logging
import asyncio
import inspect
from typing import Callable, Any, TypeVar, Optional, Type
from functools import wraps

logger = logging.getLogger(__name__)

# Type variable for generic function
F = TypeVar('F', bound=Callable[..., Any])


def _calculate_delay(attempt: int, delay: float, backoff: bool) -> float:
    """
    Calculate delay for retry attempt.
    
    Args:
        attempt: Current attempt number (0-indexed).
        delay: Base delay in seconds.
        backoff: If True, use exponential backoff; if False, use fixed delay.
    
    Returns:
        Delay time in seconds.
    
    Example:
        >>> _calculate_delay(0, 1, True)  # 1 * 2^0 = 1
        >>> _calculate_delay(1, 1, True)  # 1 * 2^1 = 2
        >>> _calculate_delay(2, 1, False) # 1 (fixed)
    """
    if backoff:
        return delay * (2 ** attempt)
    return delay


def _handle_retry(
    attempt: int,
    attempts: int,
    func_name: str,
    error: Exception,
    current_delay: float,
    on_retry: Optional[Callable[[int, Exception], None]] = None
) -> None:
    """
    Handle retry logic: logging and callback execution.
    
    Args:
        attempt: Current attempt number.
        attempts: Total number of attempts.
        func_name: Name of the function being retried.
        error: The exception that was raised.
        current_delay: Delay before next retry.
        on_retry: Optional callback function.
    """
    # Call callback if provided
    if on_retry:
        try:
            on_retry(attempt + 1, error)
        except Exception as callback_error:
            logger.warning(f"on_retry callback failed: {str(callback_error)}")
    
    logger.warning(
        f"Function '{func_name}' attempt {attempt + 1}/{attempts} "
        f"failed: {str(error)}. Retrying in {current_delay}s..."
    )


def _execute_retry_loop(
    func: Callable,
    args: tuple,
    kwargs: dict,
    attempts: int,
    delay: float,
    backoff: bool,
    exceptions: tuple[Type[Exception], ...],
    on_retry: Optional[Callable[[int, Exception], None]] = None,
    is_async: bool = False
) -> Any:
    """
    Core retry loop logic (reusable for both sync and async).
    
    Args:
        func: Function to retry.
        args: Function positional arguments.
        kwargs: Function keyword arguments.
        attempts: Maximum retry attempts.
        delay: Base delay between retries.
        backoff: Whether to use exponential backoff.
        exceptions: Tuple of exceptions to catch.
        on_retry: Optional callback on retry.
        is_async: If True, return coroutine generator instead of executing.
    
    Returns:
        Function result or async generator for async functions.
    """
    async def async_retry_logic():
        last_exception = None
        
        for attempt in range(attempts):
            try:
                return await func(*args, **kwargs)
            except exceptions as e:
                last_exception = e
                
                if attempt == attempts - 1:
                    logger.error(
                        f"Async function '{func.__name__}' failed after {attempts} attempts: {str(e)}"
                    )
                    raise
                
                current_delay = _calculate_delay(attempt, delay, backoff)
                _handle_retry(attempt, attempts, func.__name__, e, current_delay, on_retry)
                await asyncio.sleep(current_delay)
            except Exception as e:
                logger.error(
                    f"Async function '{func.__name__}' raised unexpected exception: {str(e)}"
                )
                raise
        
        if last_exception:
            raise last_exception
    
    def sync_retry_logic():
        last_exception = None
        
        for attempt in range(attempts):
            try:
                return func(*args, **kwargs)
            except exceptions as e:
                last_exception = e
                
                if attempt == attempts - 1:
                    logger.error(
                        f"Function '{func.__name__}' failed after {attempts} attempts: {str(e)}"
                    )
                    raise
                
                current_delay = _calculate_delay(attempt, delay, backoff)
                _handle_retry(attempt, attempts, func.__name__, e, current_delay, on_retry)
                time.sleep(current_delay)
            except Exception as e:
                logger.error(
                    f"Function '{func.__name__}' raised unexpected exception: {str(e)}"
                )
                raise
        
        if last_exception:
            raise last_exception
    
    if is_async:
        return async_retry_logic()
    return sync_retry_logic()


def retry(
    func: Callable,
    attempts: int = 3,
    delay: float = 1,
    backoff: bool = True,
    *args,
    **kwargs
) -> Any:
    """
    Retry a function call with exponential backoff.
    
    Can be used as a direct function wrapper or helper with arguments.
    
    Args:
        func: Callable function to execute.
        attempts: Maximum number of retry attempts. Defaults to 3.
        delay: Initial delay between retries in seconds. Defaults to 1.
        backoff: If True, uses exponential backoff (delay * 2^attempt).
                 If False, uses fixed delay. Defaults to True.
        *args: Positional arguments to pass to the function.
        **kwargs: Keyword arguments to pass to the function.
    
    Returns:
        The return value of the successful function call.
    
    Raises:
        Exception: Re-raises the last exception if all attempts fail.
    
    Example:
        >>> result = retry(lambda: api_call(), attempts=5, delay=2)
        >>> result = retry(lambda: requests.get(url), delay=2, attempts=3)
    """
    return _execute_retry_loop(
        func=func,
        args=args,
        kwargs=kwargs,
        attempts=attempts,
        delay=delay,
        backoff=backoff,
        exceptions=(Exception,),
        is_async=False
    )


def retry_decorator(
    attempts: int = 3,
    delay: float = 1,
    backoff: bool = True,
    exceptions: Optional[tuple[Type[Exception], ...]] = None,
    on_retry: Optional[Callable[[int, Exception], None]] = None
) -> Callable[[F], F]:
    """
    Decorator for retrying functions with exponential backoff.
    
    Automatically retries a function if it raises an exception.
    Supports selective exception handling and custom callbacks.
    
    Args:
        attempts: Maximum number of retry attempts. Defaults to 3.
        delay: Initial delay between retries in seconds. Defaults to 1.
        backoff: If True, uses exponential backoff (delay * 2^attempt).
                 If False, uses fixed delay. Defaults to True.
        exceptions: Tuple of exception types to catch. If None, catches all exceptions.
                    Defaults to None.
        on_retry: Optional callback function called on each retry.
                  Receives (attempt_number, exception) as arguments.
                  Defaults to None.
    
    Returns:
        Decorated function that retries on failure.
    
    Raises:
        Exception: Re-raises the last exception if all attempts fail.
    
    Example:
        >>> @retry_decorator(attempts=5, delay=1)
        >>> def unstable_api_call():
        ...     return requests.get('http://api.example.com')
        
        >>> @retry_decorator(attempts=3, exceptions=(ConnectionError, TimeoutError))
        >>> def call_external_api():
        ...     pass
    """
    if not exceptions:
        exceptions = (Exception,)
    
    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            return _execute_retry_loop(
                func=func,
                args=args,
                kwargs=kwargs,
                attempts=attempts,
                delay=delay,
                backoff=backoff,
                exceptions=exceptions,
                on_retry=on_retry,
                is_async=False
            )
        
        return wrapper
    
    return decorator


def async_retry_decorator(
    attempts: int = 3,
    delay: float = 1,
    backoff: bool = True,
    exceptions: Optional[tuple[Type[Exception], ...]] = None,
    on_retry: Optional[Callable[[int, Exception], Any]] = None
) -> Callable[[F], F]:
    """
    Async version of retry decorator for use with async functions.
    
    Args:
        attempts: Maximum number of retry attempts. Defaults to 3.
        delay: Initial delay between retries in seconds. Defaults to 1.
        backoff: If True, uses exponential backoff. Defaults to True.
        exceptions: Tuple of exception types to catch. If None, catches all.
                    Defaults to None.
        on_retry: Optional async callback function called on each retry.
                  Defaults to None.
    
    Returns:
        Decorated async function that retries on failure.
    
    Example:
        >>> @async_retry_decorator(attempts=3, delay=1)
        >>> async def fetch_data():
        ...     return await http_client.get('http://api.example.com')
    """
    if not exceptions:
        exceptions = (Exception,)
    
    def decorator(func: F) -> F:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            return await _execute_retry_loop(
                func=func,
                args=args,
                kwargs=kwargs,
                attempts=attempts,
                delay=delay,
                backoff=backoff,
                exceptions=exceptions,
                on_retry=on_retry,
                is_async=True
            )
        
        return wrapper
    
    return decorator