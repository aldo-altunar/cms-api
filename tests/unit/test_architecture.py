import ast
import unittest
from pathlib import Path

APP = Path(__file__).resolve().parents[2] / "app"
FORBIDDEN_IN_CORE = ("fastapi", "sqlalchemy", "pydantic", "starlette", "dotenv")


def imported_modules(path: Path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            yield node.module


class DependencyRuleTests(unittest.TestCase):
    def test_domain_and_application_are_framework_free(self):
        files = [p for layer in ("domain", "application") for p in APP.glob(f"*/{layer}/*.py")]
        self.assertTrue(files)
        for path in files:
            for module in imported_modules(path):
                with self.subTest(file=str(path.relative_to(APP)), module=module):
                    self.assertFalse(module.split(".")[0] in FORBIDDEN_IN_CORE)
                    self.assertNotIn(".infrastructure", module)
                    self.assertNotIn(".api", module)
                    self.assertNotEqual(module, "app.config")


if __name__ == "__main__":
    unittest.main()
