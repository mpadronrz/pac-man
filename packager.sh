#!/bin/bash

APP_NAME="pac-man"
DIST_DIR="dist"
BUILD_DIR="build"

echo "--- Starting packaging process for $APP_NAME ---"

# 1. Clean previous builds
echo "Cleaning old directories..."
rm -rf "$DIST_DIR" "$BUILD_DIR" "${APP_NAME}.spec"

# 2. Run PyInstaller via uv
echo "Running PyInstaller with uv..."
uv run pyinstaller --noconfirm --onefile --windowed \
    --paths "src" \
    --paths "libs" \
    --add-data "assets:assets" \
    --add-data "default_files:default_files" \
    --hidden-import "pygame" \
    --collect-all "pydantic" \
    "${APP_NAME}.py"

# Check if PyInstaller succeeded
if [ $? -ne 0 ]; then
    echo "Error: PyInstaller failed."
    exit 1
fi

# 3. Copy external files to the dist/ folder
echo "Copying configuration files and external assets..."

# Copy JSON files
if [ -f "config.json" ]; then
    cp "config.json" "$DIST_DIR/"
else
    echo "Warning: config.json not found in root."
fi

if [ -f "highscores.json" ]; then
    cp "highscores.json" "$DIST_DIR/"
else
    echo "Warning: highscores.json not found in root (will be created on play)."
fi

# Copy assets folder
if [ -d "assets" ]; then
    cp -r "assets" "$DIST_DIR/"
else
    echo "Error: assets/ directory not found."
    exit 1
fi

# Copy default_files folder
if [ -d "default_files" ]; then
    echo "Copying default_files to dist..."
    cp -r "default_files" "$DIST_DIR/"
else
    echo "Warning: default_files/ directory not found in root."
fi

# 4. Set execution permissions
echo "Setting execution permissions for the binary..."
chmod +x "$DIST_DIR/$APP_NAME"

echo "--- Process completed successfully ---"
echo "Game is packaged in: $DIST_DIR"