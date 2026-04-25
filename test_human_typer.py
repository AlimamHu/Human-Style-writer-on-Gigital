import time
from human_typer import human_type

print("Waiting 3 seconds... Switch to a text editor or stay here.")
time.sleep(3)

test_text = "This is a human-like typing test. It should include some pauses, like this... and maybe a mistake?"
print(f"Starting to type: {test_text}")
human_type(test_text)
print("\nTest complete.")
