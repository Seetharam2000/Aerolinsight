# Cancellation visualizations (test harness)

This small module implements a minimal `CancellationVisualizer` with three advanced visualizations and includes a pytest test that runs the visualizations on a synthetic dataset.

How to run tests (Windows PowerShell):

```powershell
python -m pip install -r requirements.txt
pytest -q
```

Notes:
- The plotting backend is set to `Agg` so tests run in headless environments.
- The module creates `outputs/` with PNG files when `generate_all_visualizations()` is executed.

Upload size note:
- This project sets Streamlit's maximum upload size to 1024 MB (1 GB). If you run the Streamlit app, the app will accept uploads up to 1 GB. Large uploads may require substantial memory and disk space; consider processing large files in chunks or on a server with more resources.
