class Pagination:
    """
    Simple pagination utility for FastAPI dependencies.

    Attributes:
        limit (int): Maximum number of items to return. Default is 10.
        offset (int): Number of items to skip. Default is 0.
    """

    def __init__(self, limit: int = 10, offset: int = 0):
        self.limit: int = limit
        self.offset: int = offset


# Instance of Pagination for dependency injection
pagination = Pagination()
