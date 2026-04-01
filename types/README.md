# 🟧 data-security-and-privacy local typings and type stubs

This folder is for **local IDE intellisense only**.

Use it to keep custom typing artifacts that improve editor autocomplete and static analysis without affecting Databricks runtime deployment.

## 🟦 Supported file types

- TypeScript definitions: `*.d.ts`
- Python type stubs: `*.pyi`

## 🟦 Example layout

```text
types/
  databricks-sdk.d.ts
  pyspark/
    sql/
      functions.pyi
```

## 🟦 Notes

- Files in this folder are not included in bundle sync by default because `databricks.yml` sync includes source and packaging files (`code/**`, `jobs/**`, `pyproject.toml`, `uv.lock`, and `requirements.txt`) but not `types/**`.
- Keep stubs lightweight and focused on signatures your team uses often.

## 🟦 Pyright integration

The workspace now includes `pyrightconfig.json` with:

- `stubPath: "types"`
- `extraPaths: ["types"]`

This lets Pyright and VS Code use stubs in this folder for local intellisense and type checking.
