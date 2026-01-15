from util import load_json_file

import os
import re
import argparse
import cv2

def get_next_available(filepath: str) -> str:
    suffix = 0
    filename = filepath[:-4]
    extension = filepath[-3:]
    
    new_name = f'{filename}_{suffix}.{extension}'
    
    while os.path.exists(new_name):
        suffix += 1
        new_name = f'{filename}_{suffix}.{extension}'
    
    return new_name

def trim_files(version: str) -> None:
    results = load_json_file(f"./dataset_utils/json/results_{version}.json")
    dataset = load_json_file(f"./dataset_utils/json/MSASL_{version}.json")
    
    root_dir = f'./dataset_utils/raw_{version}'
    out_dir = f'./dataset_utils/clips_{version}'
    
    if not (results and dataset):
        return
    
    print(f"Processing '{root_dir}'")
    
    # process each word
    for data in dataset:
        word = data['clean_text']
        id = re.search(r'\/watch\?v=([^&]*)', data['url']).group(1)
        
        start = int(data['start'])
        end = int(data['end'])
        
        filepath = os.path.join(root_dir, f'{id}.mp4')
        out_path = get_next_available(os.path.join(out_dir, f'{word}.mp4'))
        
        # make sure source file exists
        if not os.path.exists(filepath):
            continue
        
        cap = cv2.VideoCapture(filepath)
        
        # make sure capture loaded
        if not cap.isOpened():
            print(f"ERROR: Failed to open '{filepath}'")
            continue
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        
        # make sure target directory exists
        os.makedirs(out_dir, exist_ok=True)
        
        # open new video writer
        fourcc = cv2.VideoWriter.fourcc(*'mp4v')
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        out = cv2.VideoWriter(out_path, fourcc, fps, (width, height))
        
        if not out.isOpened():
            print(f"ERROR: Failed to open '{out_path}'")
        
        # trim clip
        curr = start
        while curr <= end and cap.isOpened():
            ret, frame = cap.read()
            
            if not ret:
                break
            
            out.write(frame)
            curr += 1
        
        # release resources
        cap.release()
        out.release()
        
        print(f"    Saved to {out_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    
    # setup arguments
    parser.add_argument(
        '-d', '--dataset', action='append',
        help="The datasets to analyze. From a list of ['train', 'val', 'test']. Can be specified multiple times",
        default=[]
    )
    
    args = parser.parse_args()
    
    if len(args.dataset) == 0:
        args.dataset = ['train', 'val', 'test']
    
    # analyze files
    for dataset in args.dataset:
        trim_files(dataset)