#!/usr/bin/env bash
set -e

# ==============================================================================
# myUMBC CLI Installer
# Installs myumbc globally to ~/.local/bin or /usr/local/bin
# ==============================================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_SOURCE="${SCRIPT_DIR}/bin/myumbc"

echo "📦 Installing myUMBC CLI..."

# 1. Install dependencies (handles standard, user, and break-system-packages environments)
echo "   ↳ Checking Python dependencies..."
python3 -m pip install -q -r "${SCRIPT_DIR}/requirements.txt" 2>/dev/null || \
python3 -m pip install -q --user -r "${SCRIPT_DIR}/requirements.txt" 2>/dev/null || \
python3 -m pip install -q --break-system-packages -r "${SCRIPT_DIR}/requirements.txt" 2>/dev/null || true

# 2. Determine target install directory in PATH
TARGET_DIR="${HOME}/.local/bin"
if [ ! -d "${TARGET_DIR}" ]; then
    mkdir -p "${TARGET_DIR}"
fi

TARGET_BIN="${TARGET_DIR}/myumbc"

echo "   ↳ Linking binary to ${TARGET_BIN}..."
ln -sf "${BIN_SOURCE}" "${TARGET_BIN}"
chmod +x "${TARGET_BIN}"

# Also try /usr/local/bin if writable
if [ -w "/usr/local/bin" ]; then
    ln -sf "${BIN_SOURCE}" "/usr/local/bin/myumbc" 2>/dev/null || true
fi

# 3. Verify executable in PATH
echo "   ↳ Verifying installation..."
if command -v myumbc >/dev/null 2>&1; then
    echo "✅ Successfully installed myumbc to $(command -v myumbc)"
    echo ""
    myumbc status || true
else
    echo "⚠️ Installed to ${TARGET_BIN}, but ~/.local/bin is not in your current PATH."
    echo "   Add the following line to your ~/.zshrc or ~/.bashrc:"
    echo '   export PATH="${HOME}/.local/bin:${PATH}"'
fi

echo ""
echo "🚀 You can now run 'myumbc' from any directory!"
