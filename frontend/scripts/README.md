# Exercise Scripts Setup

## Prerequisites

1. **Python 3.8+** must be installed on your system
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   Or if you have multiple Python versions:
   ```bash
   pip3 install -r requirements.txt
   ```

## Required Files

Make sure you have these three Python scripts in the `scripts/` folder:
- `squat.py` ✅ (already exists)
- `yoga.py` (you need to add this)
- `jumpjacks.py` (you need to add this)

## How It Works

When you click on an exercise (Squat, Yoga, or Jump Jacks) in the web app:
1. The app calls `/api/start-exercise` with the exercise name
2. The API executes the corresponding Python script (e.g., `squat.py`)
3. The Python script opens your camera and starts pose detection
4. Real-time form correction feedback is displayed in the camera window

## Testing

To test if your Python scripts work directly:
```bash
cd scripts
python squat.py
# or
python3 squat.py
```

Press 'q' in the camera window to quit.

## Troubleshooting

- **"Python not found"**: Make sure Python is installed and in your PATH
- **"Module not found"**: Run `pip install -r requirements.txt`
- **Camera not opening**: Check camera permissions and make sure no other app is using it
- **Script not running**: Check the Next.js server console for error messages

