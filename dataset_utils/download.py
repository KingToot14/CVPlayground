# Fetches a set of source videos
#
# NOTE: You will likely have trouble downloading the entire dataset
#   unless you have an academic ip or vpn. On my personal laptop,
#   I was only able to get around 500 before being limited. It may
#   be possible to download everything in small chunks, however, but
#   that's not confirmed.
#
#   Use this script at your own risk.
#   See https://github.com/yt-dlp/yt-dlp/wiki/FAQ for more information

import json
import re
import os

from time import time, sleep
import argparse

from yt_dlp import YoutubeDL

# prevent yt dlp from logging
class NoLogger:
    def error(msg):
        return
    def warning(msg):
        return
    def debug(msg):
        return

# utility function to format time
def format_time(raw_seconds: float) -> str:
    seconds = int(raw_seconds)
    minutes = seconds // 60
    seconds = seconds % 60
    hours = minutes // 60
    minutes = minutes % 60
    
    if hours == 0 and minutes == 0:
        return f"{seconds} seconds"
    elif hours == 0:
        return f"{minutes} minutes, {seconds} seconds"
    else:
        return f"{hours} hours, {minutes} minutes, {seconds} seconds"

def fetch_videos(version: str, delay: float = 5.0, clear_results: bool = False) -> None:
    dataset: list[dict]
    filename = f'./dataset_utils/json/MSASL_{version}.json'
    results_filename = f'./dataset_utils/json/results_{version}.json'
    target_dir = f'./dataset_utils/raw_{version}'
    
    # load dataset
    try:
        with open(filename, 'r') as file:
            dataset = json.load(file)
    except OSError:
        print(f"[ERROR] Cannot locate/open file '{filename}'")
        return
    
    # create output folder
    os.makedirs(target_dir,  exist_ok=True)
    
    # locate unique ids
    videos = set()
    
    for data in dataset:
        url = data['url']
        
        id = re.search(r'\/watch\?v=(\w*)', url).group(1)
        
        videos.add(id)
    
    print(f"Number of words: {len(dataset)}")
    print(f"Number of ids:  {len(videos)}")
    
    # store fetch results
    results: dict = {}
    concurrent_errors = 0
    
    # load results, if they exist
    if os.path.exists(results_filename) and os.path.getsize(results_filename) > 0:
        if clear_results:
            os.remove(results_filename)
        else:
            with open(results_filename, 'r') as file:
                results = json.load(file)
    
    for id in videos:
        if id == '':
            continue
        
        print(f"ID: '{id}'")
        
        cached = False
        
        # don't gather information about known ids
        if id in results:
            print(f"        Cached Result: {results[id]['availability']}")
            cached = True
        else:
            results[id] = {
                'availability': 'unavailable',
                'error_code': -1,
                'elapsed': -1
            }
        
        # don't re-download videos
        if f'{id}.mp4' in os.listdir(target_dir):
            print("        Already processed!")
            
            # update results json
            results[id]['availability'] = 'public'
            results[id]['error_code'] = 0
            results[id]['elapsed'] = -1
            
            with open(results_filename, 'w') as file:
                json.dump(results, file, indent=4)
            
            continue
        elif cached and results[id]['availability'] == 'unavailable':
            # don't attempt to redownload private videos
            continue
        
        yt_opts = {
            'outtmpl':              f'{target_dir}/{id}.%(ext)s',
            'ignoreerrors':         True,
            'logger':               NoLogger,
            'format':               "bestvideo[ext=mp4]/bestvideo",
        }
        
        with YoutubeDL(yt_opts) as ydl:
            # check if public
            url = f"https://www.youtube.com/watch?v={id}"
            info = ydl.extract_info(url, download=False)
            
            valid = False
            
            if not info:
                print("        Availability: Unavailable")
            elif info['availability'] == 'public':
                print("        Availability: Public")
                
                results[id]['availability'] = 'public'
                valid = True
            
            start_time = time()
            
            if valid:
                # download video
                error_code = ydl.download(url)
                results[id]['error_code'] = error_code
                
                # check error code
                if error_code == 0:
                    print(f"        SUCCESS!")
                    concurrent_errors = 0
                else:
                    print(f"        ERROR ({error_code}): likely private or deleted")
                    concurrent_errors += 1
                    
                    if concurrent_errors >= 10:
                        print("        WARNING: You may be getting limited, there have been 10+ errors in a row")
            
            # wait if needed
            elapsed = time() - start_time
            results[id]['elapsed'] = elapsed
            
            if elapsed <= 0.05:
                print(f"        No time elapsed")
            elif elapsed < delay:
                print(f"        Elapsed: {elapsed:.2f}s, sleeping for {delay - elapsed:.2f}s")
                sleep(delay - elapsed)
            else:
                print(f"        Elapsed: {elapsed:.2f}s")
            
            # update results json
            with open(results_filename, 'w') as file:
                json.dump(results, file, indent=4)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    
    # setup arguments
    parser.add_argument(
        "--delay", help="How long to wait between video fetches",
        type=float, default=5.0
    )
    
    parser.add_argument(
        '-d', '--dataset', action='append',
        help="The datasets to fetch. From a list of ['train', 'val', 'test']. Can be specified multiple times",
        default=[]
    )
    
    args = parser.parse_args()
    
    if len(args.dataset) == 0:
        args.dataset = ['train', 'val', 'test']
    
    # fetch videos
    for dataset in args.dataset:
        fetch_videos(dataset, args.delay)