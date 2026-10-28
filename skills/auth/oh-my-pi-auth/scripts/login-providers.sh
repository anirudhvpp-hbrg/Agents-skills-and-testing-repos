#!/bin/bash
set -e

# Custom command to connect to Hermes OAuth providers
PROVIDERS=("nous" "openai-codex" "qwen-oauth" "minimax-oauth" "claude" "grok" "muse" "openai" "antigravity")

# Check if hermes is installed
if ! command -v hermes &> /dev/null; then
    echo "Error: 'hermes' command not found. Please install it first."
    exit 1
fi

while true; do
    echo "--------------------------------------------------"
    echo "  Hermes OAuth Login Manager"
    echo "--------------------------------------------------"
    echo "Available OAuth Providers:"
    for i in "${!PROVIDERS[@]}"; do
        echo "$((i+1))) ${PROVIDERS[$i]}"
    done
    echo "a) All of the above"
    echo "q) Quit"
    echo "--------------------------------------------------"
    read -p "Select a provider to login (number, 'a', or 'q'): " choice

    if [[ "$choice" == "q" ]]; then
        echo "Exiting."
        break
    elif [[ "$choice" == "a" ]]; then
        for p in "${PROVIDERS[@]}"; do
            echo "Connecting to $p..."
            hermes auth add "$p" || echo "Failed to connect to $p"
        done
        break
    elif [[ "$choice" =~ ^[0-9]+$ ]] && [ "$choice" -ge 1 ] && [ "$choice" -le ${#PROVIDERS[@]} ]; then
        SELECTED=${PROVIDERS[$((choice-1))]}
        echo "Connecting to $SELECTED..."
        hermes auth add "$SELECTED" || echo "Failed to connect to $SELECTED"
        break
    else
        echo "Invalid selection. Please try again."
    fi
done

echo "--------------------------------------------------"
echo "Process complete. Check 'hermes auth list' to verify."
