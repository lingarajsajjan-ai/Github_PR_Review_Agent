FROM python:3.11-slim

# Install Ollama dependencies
RUN apt-get update && apt-get install -y \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install Ollama
RUN curl https://ollama.ai/install.sh | sh

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY pr_review_agent.py .
COPY .env .

# Pull AI model (do this during build to save startup time)
RUN ollama serve & \
    sleep 5 && \
    ollama pull codellama:7b

# Expose port
EXPOSE 8000

# Start Ollama in background and run app
CMD ["sh", "-c", "ollama serve & sleep 5 && python pr_review_agent.py"]
