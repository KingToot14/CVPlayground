import path from "node:path";
import process from "node:process";

import { app, BrowserWindow } from "electron";
import { HandLandmarker, FilesetResolver } from "@mediapipe/tasks-vision";
import grpc from "@grpc/grpc-js";
import protoLoader from "@grpc/proto-loader";

//#region Initialization
const PROTO_PATH = path.join(import.meta.dirname, '..', 'proto', 'landmarker.proto');
let landmarkerRPC = null;

function createWindow() {
    const win = new BrowserWindow({
        width: 100,
        height: 100,
        show: true,
        frame: false,
        opacity: 0.0,
        skipTaskbar: true,
        webPreferences: {
            webgl: true,
            backgroundThrottling: false,
            offscreen: false,
            contextIsolation: false,
        }
    });

    win.loadFile("index.html");
}

app.whenReady().then(() => {
    createWindow();
    createServer();
    // createLandmarker();

    // Create new window on Mac
    app.on('activate', () => {
        if (BrowserWindow.getAllWindows().length === 0) createWindow();
    })
});

// Close app on Windows + Unix
app.on('window-all-closed', () => {
    if (process.platform !== 'darwin') app.quit();
})

//#endregion

//#region Landmarker
let webcamRunning = false;
let landmarker = null;

async function createLandmarker() {
    console.log("Resolving Filset")
    const vision = await FilesetResolver.forVisionTasks("/mediapipe/wasm");

    console.log("Loading Landmarker")
    landmarker = await HandLandmarker.createFromOptions(vision, {
        baseOptions: {
            modelAssetPath: "/mediapipe/models/hand_landmarker.task",
            delegate: "GPU",
        },
        runningMode: "VIDEO",
        numHands: 2,
    });

    console.log("Landmarker Ready")
}

//#endregion

//#region gRPC Server
function createServer() {
    // Load gRPC
    let packageDefinition = null;

    try {
        packageDefinition = protoLoader.loadSync(
            PROTO_PATH,
            {
                keepCase: true,
                longs: String,
                enums: String,
                defaults: true,
                oneofs: true
            }
        );
    } catch (error) {
        console.error("Failed to load proto file:", error);
    }

    if (!packageDefinition) {
        console.error("Package Definition failed to load!");
    }

    const protoDescriptor = grpc.loadPackageDefinition(packageDefinition);
    landmarkerRPC = protoDescriptor.landmarker.Landmarker

    let server = new grpc.Server();

    server.addService(landmarkerRPC.service, {
        getProcessId: getProcessId,
        terminate: terminate,
        sendMessage: sendMessage,
        processVideo: processVideo,
    })

    server.bindAsync('0.0.0.0:50051', grpc.ServerCredentials.createInsecure(), (error, port) => {
        if (error) {
            console.error(error.message);
            return
        } else {
            console.log("Running gRPC server on 0.0.0.0:50051");
        }
    });
}

function getProcessId(call, callback) {
    callback(null, {
        success: true,
        message: process.pid,
    })
}

function terminate(call, callback) {
    app.quit();

    console.log("Shutting Down!");

    callback(null, {
        success: true,
        message: 'Terminating'
    });
}

function sendMessage(call, callback) {
    let message = call.request;
    
    console.log(`Received: ${message.message}`);

    callback(null, {
        success: true,
        message: 'Received Message'
    });
}

function processVideo(call) {

}

//#endregion

// --- Capturing --- //
function hasUserMedia() {
    return !!navigator.mediaDevices?.getUserMedia;
}

function start_navigation(system) {
    // Make sure landmarker is set up
    if (!landmarker) {
        console.warn("Landmarker not set up yet!");
        return;
    }

    // Make sure we have camera access
    if (!hasUserMedia()) {
        console.warn("getUserMedia() not supported!");
        return;
    }

    // Allow webcam video stream
    const video = document.getElementById("landmarker_src");

    // Toggle running mode
    if (webcamRunning) {
        webcamRunning = false;
    } else {
        webcamRunning = true;
        
        // Initialize navigation system
        pywebview.api.start_navigation(system)
    }

    // Load webcam
    const constraints = { video: true };

    navigator.mediaDevices.getUserMedia(constraints).then(
        (stream) => {
            video.srcObject = stream;
            video.addEventListener("loadeddata", predictWebcam);
        }
    );

    let lastVideoTime = -1;
    let results = undefined;

    console.log(video);
    
    // Predict landmarks
    async function predictWebcam() {
        let startTimeMs = performance.now();
        
        if (lastVideoTime !== video.currentTime) {
            lastVideoTime = video.currentTime;
            results = landmarker.detectForVideo(video, startTimeMs);
        }
        
        // send landmarks
        if (results) {
            pywebview.api.handle_landmarks(results)
        }

        // If running, wait for browser to be ready
        if (webcamRunning === true) {
            window.requestAnimationFrame(predictWebcam);
        // Otherwise, close stream
        } else {
            video.srcObject.getTracks().forEach((track) => {
                track.stop();
            })
        }
    }
}

function start_navigation_0(system) {
    // Make sure landmarker is set up
    if (!landmarker) {
        console.warn("Landmarker not set up yet!");
        return;
    }

    // Make sure we have camera access
    if (!hasUserMedia()) {
        console.warn("getUserMedia() not supported!");
        return;
    }

    // Allow webcam video stream
    const video = document.getElementById("landmarker_src");

    // Toggle running mode
    if (webcamRunning) {
        webcamRunning = false;
    } else {
        webcamRunning = true;
        
        // Initialize navigation system
        pywebview.api.start_navigation(system)
    }

    // Load webcam
    const constraints = { video: true };

    navigator.mediaDevices.getUserMedia(constraints).then(
        (stream) => {
            video.srcObject = stream;
            video.addEventListener("loadeddata", predictWebcam);
        }
    );

    let lastVideoTime = -1;
    let results = undefined;

    console.log(video);
    
    // Predict landmarks
    async function predictWebcam() {
        let startTimeMs = performance.now();
        
        if (lastVideoTime !== video.currentTime) {
            lastVideoTime = video.currentTime;
            results = landmarker.detectForVideo(video, startTimeMs);
        }
        
        // send landmarks
        if (results) {
            pywebview.api.handle_landmarks(results)
        }

        // If running, wait for browser to be ready
        if (webcamRunning === true) {
            window.requestAnimationFrame(predictWebcam);
        // Otherwise, close stream
        } else {
            video.srcObject.getTracks().forEach((track) => {
                track.stop();
            })
        }
    }
}