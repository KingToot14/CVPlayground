from landmarkers import LandmarkerWeb

if __name__ == '__main__':
    with LandmarkerWeb() as landmarker:
        landmarker.send_message('Test!')