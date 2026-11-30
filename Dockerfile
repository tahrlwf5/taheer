
FROM python:3.11-slim

WORKDIR /pdf

RUN mkdir -p /pdf && chmod 777 /pdf

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    ocrmypdf \
    tesseract-ocr \
    ghostscript \
    qpdf \
    tree \
    && rm -rf /var/lib/apt/lists/*

# Install main requirements
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Install libgenesis requirements
COPY libgenesis/requirements.txt /tmp/libgenesis-requirements.txt
RUN pip install --no-cache-dir -r /tmp/libgenesis-requirements.txt

# Copy project files
COPY . .

# Start bot
CMD ["python", "-u", "__main__.py"]
