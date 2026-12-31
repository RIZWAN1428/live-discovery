class SourceUnavailable(Exception):
    """An outside source could not give us a usable answer."""

class InvalidSearch(Exception):
    """The user needs to change something in the search."""