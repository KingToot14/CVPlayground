# Analyzes and calculates statistics for a dataset
#  - Number of word occurances
#  - Number of source videos
#  - Number of unique words

import argparse
import json
import re

def analyze_file(version: str) -> None:
    dataset: list[dict]
    file_name = f"./dataset_utils/json/MSASL_{version}.json"
    
    # load dataset
    try:
        with open(file_name, 'r') as file:
            dataset = json.load(file)
    except OSError:
        print(f"[ERROR] Failed to locate/open file: '{file_name}")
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
    
    # calculate statistics
    largest_ids = sorted(unique_ids.keys(), key=lambda x: len(unique_ids[x]), reverse=True)
    largest_words = sorted(word_occurances.keys(), key=lambda x: word_occurances[x], reverse=True)
    
    # results
    print(f"\n---- Results: {version} ----")
    print(f"Dataset:")
    print(f"    Number of Snippets: {len(dataset)}")
    print(f"    Number of Videos:   {len(unique_ids)}")
    print(f"    Number of Words:    {len(word_occurances)}")
    
    print(f"\nVideos:")
    print(f"    Average Word Count: {float(len(dataset)) / len(unique_ids):.2f}")
    print(f"    Largest Word Counts:")
    for i in range(5):
        print(f"        '{largest_ids[i]}': {len(unique_ids[largest_ids[i]])}")
    
    print(f"\nWords:")
    print(f"    Average Word Occurances: {float(len(dataset)) / len(word_occurances):.2f}")
    print(f"    Largest Word Ocurrances:")
    for i in range(5):
        print(f"        '{largest_words[i]}': {word_occurances[largest_words[i]]}")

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
        analyze_file(dataset)