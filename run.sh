#!/bin/bash
# Run the PR Review Agent (activates venv and installs deps if needed)

cd "$(dirname "$0")"

if [ ! -d "venv" ]; then
    echo "No venv found. Running setup first..."
    chmod +x setup.sh
    ./setup.sh
fi

source venv/bin/activate
python pr_review_agent.py
