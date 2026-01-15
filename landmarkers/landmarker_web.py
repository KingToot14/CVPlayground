# The landmarker can either be used as a camera + landmarker, or just a landmarker
#  - Landmarker: Takes an image matrix and sends it to web app (likely slow)
#  - Camera: Two modes - continuous (constantly takes a live feed) or on-demand (only takes a picture when )

import subprocess
from landmarkers.proto import landmarker_pb2 as protobuf, landmarker_pb2_grpc as protobuf_grpc
import grpc

import shutil
import signal
import time

class LandmarkerWeb:
    def __init__(self, port: int = 50051, auto_connect: bool =True, auto_start_electron: bool = True,
                 max_connect_seconds: int = 10):
        self.port = port
        self.electron = None
        self.stub = None
        
        # cleanup signals
        signal.signal(signal.SIGINT, self.close)
        signal.signal(signal.SIGTERM, self.close)
        
        # auto starting
        if auto_start_electron:
            self.start_electron()
        
        if auto_connect:
            self.connect(max_seconds=max_connect_seconds)
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
    
    def is_setup(self) -> protobuf.Status:
        if not self.electron:
            return protobuf.Status(
                success=False,
                message="Server not loaded"
            )
        if not self.stub:
            return protobuf.Status(
                success=False,
                message="Client not loaded"
            )
        
        return protobuf.Status(
            success=True,
            message="Ready"
        )
    
    def start_electron(self) -> None:
        print("[Web Landmarker] Starting Electron server")
        
        npm_path = shutil.which('npm')
        self.electron = subprocess.Popen(
            [npm_path, 'run', '--silent', 'start', '-w', 'landmarker-web']
        )
    
    def connect(self, port: int = -1, start_electron: bool = True, max_seconds: int = 10) -> bool:
        if not self.electron:
            if start_electron:
                self.start_electron()
            else:
                print("[Web Landmarker] ERROR: Electron process not started yet, failed to connect")
                return False
        
        if self.stub:
            print("[Web Landmarker] Already connected")
            return False
        
        if port == -1:
            port = self.port
        
        address = f'localhost:{port}'
        channel = grpc.insecure_channel(address)
        self.stub = protobuf_grpc.LandmarkerStub(channel)
        
        # verify connection
        print("[Web Landmarker] Waiting for connection verification...")
        elapsed = 0
        
        while True:
            result: protobuf.PIDStatus = self.stub.GetProcessId(protobuf.Empty())
            
            if result.success:
                print("[Web Landmarker] Connected successfully!")
                self.electron_pid = result.pid
                
                return True
            
            time.sleep(1.0)
            
            elapsed += 1
            if elapsed >= max_seconds:
                print(f"[Web Landmarker] ERROR: Count not verify connection after {elapsed} seconds")
                return False
    
    def send_message(self, message: str) -> protobuf.Status:
        status = self.is_setup()
        
        if not status.success:
            return status
        
        return self.stub.SendMessage(
            protobuf.SimpleMessage(message=message)
        )
    
    def close(self, force_terminate=True) -> protobuf.Status:
        if self.electron:
            if not self.stub:
                print("[Web Landmarker] WARNING: gRPC connection not created, temporarily creating one to terminate Electron")
                self.connect()
            
            status: protobuf.Status = self.stub.Terminate(protobuf.TerminateParams(
                forceTerminate=force_terminate
            ))
            
            # check if termination was successful
            if status.success:
                print(f"[Web Landmarker] Successfully closed Electron")
                self.electron = None
            else:
                print(f"[Web Landmarker] ERROR: Failed to terminate Electron: {status.message}")
            
            return status

if __name__ == "__main__":
    LandmarkerWeb()