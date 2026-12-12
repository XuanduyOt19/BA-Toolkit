"""Optional PlantUML render check. Keep diagrams and rendered bytes off disk."""
import subprocess
from pathlib import Path


def render_check(content, jar, source_path=None):
    jar_path = Path(jar).resolve()
    if not jar_path.is_file():
        return {"success": False, "errors": [f"PlantUML JAR not found: {jar_path}"]}
    try:
        result = subprocess.run(
            ["java", "-Djava.awt.headless=true", "-jar", str(jar_path), "-charset", "UTF-8", "-tpng", "-pipe"],
            input=content.encode("utf-8"), capture_output=True, timeout=30,
            cwd=Path(source_path).resolve().parent if source_path else None,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return {"success": False, "errors": [f"PlantUML render failed: {error}"]}
    if result.returncode or not result.stdout.startswith(b"\x89PNG\r\n\x1a\n"):
        message = result.stderr.decode("utf-8", errors="replace").strip() or "No valid PNG returned."
        return {"success": False, "errors": [f"PlantUML render failed: {message}"]}
    return {"success": True, "errors": []}
