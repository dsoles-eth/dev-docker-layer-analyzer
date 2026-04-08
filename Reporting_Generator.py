import docker
import yaml
import datetime
from typing import List, Dict, Optional, Any, Tuple
from dataclasses import dataclass, field
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.style import Style
from rich import box

@dataclass
class LayerInfo:
    """Represents information about a single Docker layer."""
    id: str
    created_by: str
    size: int
    cumulative_size: int
    layer_index: int

    @property
    def human_readable_size(self) -> str:
        """Converts bytes to human readable format."""
        if self.size < 1024:
            return f"{self.size}B"
        elif self.size < 1024 ** 2:
            return f"{self.size / 1024:.2f}KB"