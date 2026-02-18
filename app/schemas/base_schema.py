from abc import ABC, abstractmethod


class BaseSchema(ABC):

    @abstractmethod
    def fixed_column_mapping(self):
        """Return mapping of raw column -> standardized column"""
        pass

    @abstractmethod
    def table_name(self):
        """Return table name"""
        pass
