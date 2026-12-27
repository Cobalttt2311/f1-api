from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class IStandingsRepositoryV2(ABC):
    @abstractmethod
    def get_drivers_standings(
        self, year: int, sort_by: Optional[str], sort_dir: Optional[str]
    ) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_constructors_standings(
        self, year: int, sort_by: Optional[str], sort_dir: Optional[str]
    ) -> List[Dict[str, Any]]: ...
