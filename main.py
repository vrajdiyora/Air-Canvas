"""Air Canvas: local Streamlit webcam drawing app."""
import cv2
import numpy as np
import streamlit as st
from canvas_logic import (
    WIDTH, HEIGHT, TOOLBAR_HEIGHT, TOOLS, PROMPTS,
    gesture_mode, toolbar_index, smooth, inside_canvas,
)
from trackingModule import handDetector


class AudioFeedback:
    """Optional, original non-musical sound effects; safe without an audio device."""
    def __init__(self):
        self.sounds = {}
        try:
            import pygame
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1)
            rate, _, channels = pygame.mixer.get_init()
            rng = np.random.default_rng(42)
            for key, duration, volume in (("select", .06, .20), ("draw", .11, .045),
                                          ("erase", .16, .06)):
                n = max(1, int(rate * duration))
                envelope = np.linspace(1, 0, n) ** 2
                noise = rng.uniform(-1, 1, n)
                samples = (noise * envelope * volume * 32767).astype(np.int16)
                if channels > 1:
                    samples = np.repeat(samples[:, None], channels, axis=1)
                self.sounds[key] = pygame.sndarray.make_sound(np.ascontiguousarray(samples))
        except Exception:
            self.sounds = {}

    def play(self, name):
        sound = self.sounds.get(name)
        if sound is not None:
            try:
                sound.play()
            except Exception:
                pass


class AirCanvas:
    def __init__(self):
        self.canvas = np.full((HEIGHT, WIDTH, 3), 255, dtype=np.uint8)
        self.cap = None
        self.detector = None
        self.audio = None
        self.tool = 6
        self.previous = None
        self.hover = None
        self.prompt = 0
        self.mode = "idle"

    def start(self, device):
        self.stop()
        cap = cv2.VideoCapture(device)
        if not cap.isOpened():
            cap.release()
            raise RuntimeError("Camera unavailable. Check permissions or try a different camera index.")
        try:
            self.detector = handDetector()
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)
            self.cap = cap
        except Exception:
            cap.release()
            raise

    def stop(self):
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        if self.detector is not None:
            self.detector.close()
            self.detector = None
        self.previous = self.hover = None
        self.mode = "idle"

    def clear(self):
        self.canvas[:] = 255
        self.previous = None

    def select(self, index):
        if index == 0:
            self.clear()
        else:
            self.tool = index

    def play(self, name, enabled):
        if enabled:
            if self.audio is None:
                self.audio = AudioFeedback()
            self.audio.play(name)

    def render(self, frame, brush, eraser, opacity, landmarks, sounds):
        frame = cv2.flip(cv2.resize(frame, (WIDTH, HEIGHT)), 1)
        self.detector.HandDetection(frame, draw=landmarks)
        points = self.detector.findPosition(frame, draw=False)
        mode = gesture_mode(self.detector.fingers_Fisted_Splayed())
        cursor = None
        if mode == "select" and len(points) == 21:
            self.previous = None
            a, b = points[8][1:], points[12][1:]
            cursor = tuple((x + y) // 2 for x, y in zip(a, b))
            index = toolbar_index(cursor)
            if index is not None and index != self.hover:
                self.select(index)
                self.play("select", sounds)
            self.hover = index
        elif mode == "draw" and len(points) == 21:
            self.hover = None
            raw = tuple(points[8][1:])
            if inside_canvas(raw):
                cursor = smooth(self.previous, raw)
                if self.previous is None:
                    self.play("erase" if self.tool == 7 else "draw", sounds)
                thickness = eraser if self.tool == 7 else brush
                cv2.line(self.canvas, self.previous or cursor, cursor, TOOLS[self.tool][1],
                         thickness, cv2.LINE_AA)
                self.previous = cursor
            else:
                self.previous = None
        else:
            self.previous = self.hover = None
        self.mode = mode

        # Blend only painted pixels so the webcam remains visible.
        ink = np.any(self.canvas < 255, axis=2)
        merged = cv2.addWeighted(frame, 1 - opacity, self.canvas, opacity, 0)
        frame[ink] = merged[ink]
        self.draw_toolbar(frame)
        if cursor is not None:
            cv2.circle(frame, cursor, 9, (45, 200, 255), 2, cv2.LINE_AA)
        return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    def draw_toolbar(self, frame):
        frame[:TOOLBAR_HEIGHT] = (30, 30, 35)
        for i, (label, color) in enumerate(TOOLS):
            x = i * (WIDTH // len(TOOLS))
            active = self.tool == i or self.hover == i
            cv2.rectangle(frame, (x + 2, 3), (x + 77, 56),
                          (90, 180, 255) if active else (78, 78, 83), 2)
            if color is not None:
                cv2.circle(frame, (x + 40, 19), 9, color, -1, cv2.LINE_AA)
                if i in (6, 7):
                    cv2.circle(frame, (x + 40, 19), 9, (170, 170, 170), 1)
            cv2.putText(frame, label, (x + 5, 46), cv2.FONT_HERSHEY_SIMPLEX,
                        .42, (245, 245, 245), 1, cv2.LINE_AA)

    def png(self):
        ok, encoded = cv2.imencode(".png", self.canvas[TOOLBAR_HEIGHT:])
        return encoded.tobytes() if ok else b""


st.set_page_config(page_title="Air Canvas", page_icon="🎨", layout="wide")
st.title("Air Canvas")
st.write("Draw with your index finger; raise your index and middle fingers to select a tool.")

if "air_canvas" not in st.session_state:
    st.session_state.air_canvas = AirCanvas()
app = st.session_state.air_canvas

with st.sidebar:
    st.header("Controls")
    device = st.number_input("Camera index", min_value=0, max_value=9, value=0, step=1)
    brush = st.slider("Brush thickness", 2, 20, 5)
    eraser = st.slider("Eraser thickness", 10, 80, 30)
    opacity = st.slider("Ink opacity", 0.3, 1.0, 0.9, 0.05)
    landmarks = st.checkbox("Show hand landmarks", value=True)
    sounds = st.checkbox("Sound effects", value=False)
    if st.button("Clear drawing", use_container_width=True):
        app.clear()
    if st.button("Next drawing prompt", use_container_width=True):
        app.prompt = (app.prompt + 1) % len(PROMPTS)
    st.info(f"Drawing prompt: {PROMPTS[app.prompt]}")
    st.caption("Run locally on the computer connected to your webcam.")

start, stop = st.columns(2)
if start.button("Start webcam", disabled=app.cap is not None, use_container_width=True):
    try:
        app.start(int(device))
        st.rerun()
    except Exception as exc:
        st.error(str(exc))
if stop.button("Stop webcam", disabled=app.cap is None, use_container_width=True):
    app.stop()
    st.rerun()


@st.fragment(run_every=0.10 if app.cap is not None else None)
def live_view():
    if app.cap is None:
        st.info("Start the webcam when you are ready.")
        st.image(app.canvas[TOOLBAR_HEIGHT:], channels="BGR", caption="Your canvas")
    else:
        try:
            ok, frame = app.cap.read()
            if not ok or frame is None:
                raise RuntimeError("Could not read a webcam frame.")
            image = app.render(frame, brush, eraser, opacity, landmarks, sounds)
            st.image(image, caption=f"Mode: {app.mode.title()} • Tool: {TOOLS[app.tool][0]}")
        except Exception as exc:
            app.stop()
            st.session_state.camera_error = str(exc)
            st.rerun()
    st.download_button("Save drawing as PNG", data=app.png(), file_name="air-canvas.png",
                       mime="image/png", on_click="ignore")


if "camera_error" in st.session_state:
    st.error(st.session_state.pop("camera_error"))
live_view()
