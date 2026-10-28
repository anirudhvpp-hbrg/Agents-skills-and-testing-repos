#!/bin/bash

# Custom command to connect to Hermes OAuth providers
# Template for a menu-driven login manager to avoid remembering provider slugs.
PROVIDERS=("nous" "openai-codex" "qwen-oauth" "minimax-oauth")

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
    exit 0
elif [[ "$choice" == "a" ]]; then
    for p in "${PROVIDERS[@]}"; do
        echo "Connecting to $p..."
        hermes auth add "$p"
    done
elif [[ "$choice" =~ ^[0-9]+$ ]] && [ "$choice" -ge 1 ] && [ "$choice" -le ${#PROVIDERS[@]} ]; then
    SELECTED=${PROVIDERS[$((choice-1))]}
    echo "Connecting to $SELECTED..."
    hermes auth add "$SELECTED"
else
    echo "Invalid selection."
    exit 1
fi

echo "--------------------------------------------------"
echo "Process complete. Check 'hermes auth list' to verify."
