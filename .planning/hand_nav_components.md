# Landmarkers

## Landmarker
  - Standard landmarker using CPU/GPU (whatever's better)
  - Includes an on_landmark_detected function (updates hands)
  - Uses Python's mediapipe package

## Landmarker Server
  - Simliar to standard Landmarker
  - Sends landmark info over a specified port rather than updating in python
  - Uses RPC instead of my custom sockets
  - Options for two-handed detection vs all hands

## Web Landmarker
  - Launches a hidden Electron window that has the WebGL version of mediapipe rather than the python inmplementation
  - Cross-platform, stable, and actually runs well on Windows
  - Might also have a server variant (although it might be implemented through Javascript/Electron)

# Hands

I might move from a few hand types to a single hand that can handle any input

## Mouse
  - Hand position => Mouse position
  - Hand position => Moves mouse position