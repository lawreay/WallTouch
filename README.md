# WallTouch

**Turn any ordinary projector into an interactive touchscreen.**

WallTouch is an open-source computer vision project that enables users to interact with a projected computer screen using their fingers and a standard webcam.

The goal is to eliminate the need for expensive interactive whiteboards and touchscreen projectors.

## Vision

Transform an ordinary wall into an interactive digital workspace.

Users should be able to:
- Move a cursor by pointing at the projected screen.
- Click by performing a finger gesture.
- Drag and drop objects.
- Interact with presentations, applications and other desktop content.

## Technology Stack

- Python 3.11+
- OpenCV
- MediaPipe
- NumPy
- Pygame

## How It Works

1. A webcam observes the projected area.
2. Computer vision detects and tracks the user's hand.
3. The fingertip position is mapped to the projected screen.
4. Hand gestures are translated into mouse interactions.
5. The computer receives the corresponding mouse actions.

## Development Roadmap

### Phase 1: Webcam and Hand Detection
- Initialize webcam.
- Detect hands.
- Track index fingertip.
- Display tracking information.

### Phase 2: Projection Calibration
- Identify four projection corners.
- Calibrate the projected area.
- Map camera coordinates to screen coordinates.

### Phase 3: Cursor Control
- Translate fingertip movement into mouse movement.
- Improve tracking stability.
- Add cursor smoothing.

### Phase 4: Touch Interaction
- Pinch-to-click.
- Drag and drop.
- Gesture recognition.

### Phase 5: Optimization
- Improve accuracy.
- Reduce latency.
- Handle different lighting conditions.
- Improve usability and reliability.

## Hardware Requirements

- Windows PC or laptop (initial development target).
- Webcam.
- Projector.
- Flat projection surface.

## Development Philosophy

WallTouch will be developed incrementally, with working and testable features at each stage.

The priority is reliable interaction, low latency, accessibility and compatibility with ordinary classroom equipment.

## License

MIT License (planned).
