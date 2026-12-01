FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY .streamlit .streamlit
COPY app.py kpis.py style.css ./

EXPOSE 8501
CMD ["python", "-m", "streamlit", "run", "app.py"]
