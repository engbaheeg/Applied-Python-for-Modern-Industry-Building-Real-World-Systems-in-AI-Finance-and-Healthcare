
# =========================
# Section 1.4: Project Architecture: Thinking Like a Systems Engineer
# =========================
# Initializing a modern Python project using a fast package manager
$ uv init real_world_system
$ cd real_world_system

# Adding dependencies with strict versioning
$ uv add polars fastapi uvicorn pydantic

# Adding development-only tools
$ uv add --dev ruff pytest mypy
