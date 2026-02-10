# Backend Setup

## Quick Start

1. **Activate the virtual environment:**
   ```bash
   source venv/bin/activate
   ```

2. **Install dependencies (if not already installed):**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the server:**
   ```bash
   uvicorn main:app --reload --host 127.0.0.1 --port 8000
   ```
   
   Or use the startup script:
   ```bash
   ./run_server.sh
   ```

4. **Test the endpoints:**
   - Health check: http://127.0.0.1:8000/health
   - Root: http://127.0.0.1:8000/
   - API docs: http://127.0.0.1:8000/docs

## Important Notes

- **Always activate the virtual environment first** before running uvicorn
- Use `127.0.0.1` (not `127.0.01`) as the host
- Use `/health` (single slash, not `//health`) for the endpoint
- The server runs on port 8000 by default
