from abc import ABC, abstractmethod


class BaseSchema(ABC):

    @abstractmethod
    def fixed_columns(self):
        """Return fixed columns list"""
        pass

    @abstractmethod
    def table_name(self):
        """Return table name"""
        pass
