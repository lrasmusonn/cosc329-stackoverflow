# COSC 329 StackOverflow Project

## Project Overview

This project analyzes StackOverflow as a learning environment by creating a knowledge network from Python questions and answers.

The users are represented as nodes in a directed network. An edge goes from an answerer to the person who asked the question:

**Answerer → Asker**

The project also classifies questions using Bloom's Taxonomy and creates separate network visualizations for each Bloom level.

## Project Status

Main project features are complete and working.

The project currently:

- Collects StackOverflow Python question and answer data
- Saves data to CSV
- Builds a directed knowledge network
- Calculates in-degree centrality
- Calculates out-degree centrality
- Calculates hub values
- Calculates authority values
- Classifies questions using Bloom's Taxonomy
- Creates an overall network visualization
- Creates separate network visualizations for each Bloom level
- Also includes some basic tests for main project features

All 5 project tests currently pass.

## Project Structure

### `src/`

#### `fetch_data.py`

- Downloads Python questions from the Stack Exchange API
- Downloads answers associated with the questions
- Saves the collected data to `data/stackoverflow_python.csv`

#### `analyze_network.py`

- Creates the overall directed knowledge network
- Uses answerer → asker for network edges
- Uses user activity to determine node size
- Uses repeated answers between users to determine edge thickness
- Filters the visualization to approximately 20 connected users
- Calculates in-degree centrality, out-degree centrality, hub values, and authority values
- Saves the network results and overall graph

#### `classify_bloom.py`

- Classifies StackOverflow questions into Bloom's Taxonomy levels
- Uses keyword and verb matching on the question title and body
- Saves the classified dataset to `data/stackoverflow_python_bloom.csv`

#### `analyze_bloom_network.py`

- Separates the data by Bloom's Taxonomy level
- Creates a network visualization for each Bloom level
- Saves a summary of the Bloom networks

#### `test_project.py`

- Tests the main features of the project
- Checks that the data file exists
- Checks that required CSV columns exist
- Checks network direction
- Checks Bloom classification
- Checks that Bloom output contains valid levels

### `report/`

#### `cs329 project report.pdf`

Final project report containing the project methods, results, discussion, limitations, and conclusions

### `data/`

#### `stackoverflow_python.csv`

Original collected StackOverflow dataset.

#### `stackoverflow_python_bloom.csv`

Dataset with Bloom's Taxonomy classifications added.

### `outputs/`

#### `network_overall.png`

Overall StackOverflow knowledge network.

#### `centrality.csv`

Network centrality, hub, and authority results.

#### `network_bloom_remembering.png`

Network for Remembering questions.

#### `network_bloom_understanding.png`

Network for Understanding questions.

#### `network_bloom_applying.png`

Network for Applying questions.

#### `network_bloom_analyzing.png`

Network for Analyzing questions.

#### `network_bloom_evaluating.png`

Network for Evaluating questions.

#### `network_bloom_creating.png`

Network for Creating questions.

#### `bloom_summary.csv`

Summary of the number of questions, nodes, and edges for each Bloom level.

## Setup

Project done in Python 3

Create a virtual environment:

### Linux WSL / MacOS 

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Windows PowerShell

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install the required packages:

```bash
pip install -r requirements.txt
```

## Running the Project

The commands below use `python`. 
On Linux, macOS, or WSL, use `python3` instead if required.

### Collect StackOverflow Data

```bash
python src/fetch_data.py
```

### Create the Overall Network

```bash
python src/analyze_network.py
```

### Classify Questions Using Bloom's Taxonomy

```bash
python src/classify_bloom.py
```

### Create the Bloom Network Visualizations

```bash
python src/analyze_bloom_network.py
```

### Run the Tests

```bash
python src/test_project.py
```

## Current Results

The collected dataset contains:

- 273 usable question-answer interactions
- 80 unique questions with usable answers
- 322 users in the full network
- 264 directed edges in the full network

The displayed overall network contains:

- 19 users
- 19 edges
- 10 represented questions

### Bloom's Taxonomy Question Counts

- Applying: 31
- Creating: 25
- Understanding: 13
- Remembering: 4
- Evaluating: 4
- Analyzing: 3

## Testing

The project currently contains 5 tests:

1. Check that the StackOverflow data file exists
2. Check that required CSV columns exist
3. Check that network edges use answerer → asker direction
4. Check a known Bloom classification
5. Check that all Bloom classifications are valid levels

Current result:

```text
5/5 tests passed
```

## Known Limitations

The project uses a relatively small sample of recent StackOverflow Python questions. Therefore, the network does not represent all Python activity on StackOverflow.

Bloom's Taxonomy classification uses simple verb and keyword matching. Sometimes a keyword can appear in a question even when it does not match what the question is actually asking, so the classification is only an estimate.

If no matching Bloom verb is found then the question is described as **Understanding**.

The network visualization is limited to approximately 20 connected users so that it can remain readable.

## Incomplete Features / Known Bugs

Currently there are no known bugs preventing the main project features from running, and all core features have been implemented.