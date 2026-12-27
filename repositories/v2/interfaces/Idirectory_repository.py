from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Tuple


class IDirectoryRepositoryV2(ABC):
    @abstractmethod
    def get_season_drivers(self, year: int, search: Optional[str] = None) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_drivers_directory(
        self,
        search: Optional[str],
        sort_by: Optional[str],
        sort_dir: Optional[str],
        offset: int,
        limit: int,
    ) -> Tuple[int, List[Dict[str, Any]]]: ...

    @abstractmethod
    def get_driver_profile(self, driver_id: int, year: Optional[int] = None) -> Optional[Dict[str, Any]]: ...

    @abstractmethod
    def get_season_constructors(
        self, year: int, search: Optional[str] = None
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]: ...

    @abstractmethod
    def get_constructors_directory(
        self,
        search: Optional[str],
        sort_by: Optional[str],
        sort_dir: Optional[str],
        offset: int,
        limit: int,
    ) -> Tuple[int, List[Dict[str, Any]]]: ...

    @abstractmethod
    def get_circuits_directory(
        self, search: Optional[str], offset: int, limit: int
    ) -> Tuple[int, List[Dict[str, Any]]]: ...

    @abstractmethod
    def get_circuit_detail(self, circuit_id: int) -> Optional[Dict[str, Any]]: ...
