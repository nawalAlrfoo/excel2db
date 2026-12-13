"""excel2db: turn Excel files into a ready database, with relationships detected for you."""
from .loader import load_excel, load_file
from .review import build_plan, load_plan, save_plan, check_plan, plan_path
from .export import to_sql, to_sqlite, DIALECTS
from .analysis import profile

__version__ = "0.2.0"
__all__ = ["load_excel", "load_file", "build_plan", "load_plan", "save_plan", "check_plan",
           "plan_path", "to_sql", "to_sqlite", "DIALECTS",
           "profile", "__version__"]
