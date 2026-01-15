# Analyzes and calculates statistics for a dataset
#  - Number of word occurances
#  - Number of source videos
#  - Number of unique words

import argparse
import json
import re

def validate_file(version: str) -> None:
    dataset: list[dict]
    results: list[dict]
    filename = f"./dataset_utils/json/MSASL_{version}.json"
    results_filename = f"./dataset_utils/json/results_{version}.json"
    
    # load dataset
    try:
        with open(filename, 'r') as file:
            dataset = json.load(file)
    except OSError:
        print(f"[ERROR] Failed to locate/open file: '{filename}")
        return

    try:
        with open(results_filename, 'r') as file:
            results = json.load(file)
    except OSError:
        print(f"[ERROR] Failed to locate/open file: '{results_filename}")
        return
    
    unique_ids: dict[str, list[str]] = {}
    word_occurances: dict[str, int] = {}
    
    for data in dataset:
        word = data['clean_text']
        
        id = re.search(r'\/watch\?v=([^&]*)', data['url']).group(1)
        
        # group tags for each id
        if id in unique_ids:
            unique_ids[id].append(word)
        else:
            unique_ids[id] = [word]
        
        # count number of occurances
        word_occurances[word] = word_occurances.get(word, 0) + 1
    
    # locate public, downloaded videos
    public_ids: list[str] = []
    private_ids: list[str] = []
    missing_ids: list[str] = []
    error_codes: dict[int, int] = {}
    
    print(f"Results: {len(results)}")
    
    for id in unique_ids:
        # get availability
        if id in results:
            if not 'availability' in results[id]:
                print(results[id])
            if results[id]['availability'] == 'public':
                public_ids.append(id)
            else:
                private_ids.append(id)
            
            # get error codes
            error_codes[results[id]['error_code']] = error_codes.get(results[id]['error_code'], 0) + 1
        else:
            missing_ids.append(id)
    
    # locate public words
    public_words = set()
    
    for id in public_ids:
        for tag in unique_ids[id]:
            public_words.add(tag)
    
    # results
    print(f"\n---- Results: {version} ----")
    print(f"Videos:")
    print(f"    Public Videos:  {len(public_ids)} ({float(len(public_ids)) / len(unique_ids) * 100:.2f}%)")
    print(f"    Private Videos: {len(private_ids)} ({float(len(private_ids)) / len(unique_ids) * 100:.2f}%)")
    print(f"    Missing Videos: {len(missing_ids)} ({float(len(missing_ids)) / len(unique_ids) * 100:.2f}%)")
    print(f"    Processed Videos {len(public_ids) + len(private_ids)}/{len(unique_ids)} " + 
          f"({float(len(public_ids) + len(private_ids)) / len(unique_ids) * 100:.2f}%)")
    
    print(f"\nWords:")
    print(f"    Found Words: {len(public_words)}/{len(word_occurances)} " +
          f"({float(len(public_words)) / len(word_occurances) * 100:.2f}%)")
    print(f"    Missing Words: {set(word_occurances.keys()).difference(public_words)}")
    
    print(f"Error Codes:")
    for code in error_codes:
        print(f"        {code}: {error_codes[code]}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    
    # setup arguments
    parser.add_argument(
        '-d', '--dataset', action='append',
        help="The datasets to validate. From a list of ['train', 'val', 'test']. Can be specified multiple times",
        default=[]
    )
    
    args = parser.parse_args()
    
    if len(args.dataset) == 0:
        args.dataset = ['train', 'val', 'test']
    
    # analyze files
    for dataset in args.dataset:
        validate_file(dataset)