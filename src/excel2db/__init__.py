"""excel2db: turn Excel files into a ready database, with relationships detected for you."""
from .loader import load_excel
from .review import build_plan, load_plan, save_plan, check_plan, plan_path
from .export import to_sql, to_sqlite

__version__ = "0.1.0"
__all__ = ["load_excel", "build_plan", "load_plan", "save_plan", "check_plan",
           "plan_path", "to_sql", "to_sqlite", "__version__"]
