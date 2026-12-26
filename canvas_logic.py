"""Pure gesture and toolbar helpers (independent of webcam and UI)."""
WIDTH, HEIGHT, TOOLBAR_HEIGHT = 640, 480, 60
TOOLS = (
    ("Clear", None),
    ("Red", (0, 0, 255)),
    ("Orange", (0, 127, 255)),
    ("Yellow", (0, 255, 255)),
    ("Green", (0, 180, 0)),
    ("Blue", (255, 0, 0)),
    ("Black", (0, 0, 0)),
    ("Eraser", (255, 255, 255)),
)
PROMPTS = ("Apple", "Orange", "Ball", "Sun", "Flower", "House", "River",
           "Fire", "Banana", "Phone", "Laptop", "Robot")


def gesture_mode(fingers):
    """Return draw, select or idle; ignore the thumb for handedness."""
    if len(fingers) != 5:
        return "idle"
    _, index, middle, ring, little = fingers
    if ring or little:
        return "idle"
    if index and middle:
        return "select"
    if index and not middle:
        return "draw"
    return "idle"


def toolbar_index(point):
    x, y = point
    if 0 <= x < WIDTH and 0 <= y < TOOLBAR_HEIGHT:
        return x * len(TOOLS) // WIDTH
    return None


def smooth(previous, current):
    if previous is None:
        return current
    return tuple(round(0.35 * a + 0.65 * b) for a, b in zip(previous, current))


def inside_canvas(point):
    x, y = point
    return 0 <= x < WIDTH and TOOLBAR_HEIGHT <= y < HEIGHT
