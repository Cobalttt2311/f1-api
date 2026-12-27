from abc import ABC, abstractmethod
from typing import List, Optional
from models.v2.directory import (
    CircuitDetailV2Response,
    CircuitDirectoryCardItem,
    ConstructorDirectoryItem,
    DriverDirectoryItem,
    DriverProfileV2Response,
    SeasonConstructorCardItem,
    SeasonDriverCardItem,
)
from utils.query_helpers import PaginatedData


class IDirectoryServiceV2(ABC):
    @abstractmethod
    def get_season_drivers(
        self, year: int, search: Optional[str] = None
    ) -> List[SeasonDriverCardItem]: ...

    @abstractmethod
    def get_drivers_directory(
        self,
        search: Optional[str] = None,
        sort_by: Optional[str] = "full_name",
        sort_dir: Optional[str] = "asc",
        page: int = 1,
        limit: int = 15,
    ) -> PaginatedData[DriverDirectoryItem]: ...

    @abstractmethod
    def get_driver_profile(
        self, driver_id: int, year: Optional[int] = None
    ) -> Optional[DriverProfileV2Response]: ...

    @abstractmethod
    def get_season_constructors(
        self, year: int, search: Optional[str] = None
    ) -> List[SeasonConstructorCardItem]: ...

    @abstractmethod
    def get_constructors_directory(
        self,
        search: Optional[str] = None,
        sort_by: Optional[str] = "constructor_name",
        sort_dir: Optional[str] = "asc",
        page: int = 1,
        limit: int = 15,
    ) -> PaginatedData[ConstructorDirectoryItem]: ...

    @abstractmethod
    def get_circuits_directory(
        self, search: Optional[str] = None, page: int = 1, limit: int = 12
    ) -> PaginatedData[CircuitDirectoryCardItem]: ...

    @abstractmethod
    def get_circuit_detail(self, circuit_id: int) -> Optional[CircuitDetailV2Response]: ...
