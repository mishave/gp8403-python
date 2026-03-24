class GP8403Error(Exception):
    """Base GP8403 driver error."""


class GP8403AddressError(GP8403Error):
    """Raised when an invalid or unavailable address is used."""


class GP8403NotFoundError(GP8403Error):
    """Raised when a GP8403 cannot be found on the I2C bus."""

