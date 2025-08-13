@echo off
REM Change directory to your backend folder
cd /d A:\vit hackathon\backend

REM Activate virtual environment
call ..\.venv\Scripts\activate

REM Upgrade pip
python -m pip install --upgrade pip

REM Install/Upgrade torch (CPU only) and transformers
pip install --upgrade torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
pip install --upgrade transformers uvicorn fastapi

REM Start the FastAPI server
uvicorn app:app --reload
