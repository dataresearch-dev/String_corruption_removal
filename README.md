# Word Corruption Solver - Solution Implementation

To run the code open `task.exe` file inside the `dist` folder.

## Core Algorithm

### Segmentation Strategy
The solution works by **recursively taking prefixes** from the corrupted string:

1. Start with full string: `"H***oW*r*d"`
2. Try prefixes: `"H"`, `"H*"`, `"H**"`, `"H***"`, `"H***o"`, etc.
3. For each prefix that could be a word, take it and repeat on the remainder
4. Example: Take `"H***o"` → left with `"W*r*d"` → try prefixes `"W"`, `"W*"`, `"W*r"`, etc.

This creates a **tree of all possible ways to break up the string**.

### Word Matching
For each prefix, check if it could match dictionary words:
```python
def can_match(token, word):
    # Count known letters: "W*r*d" has 1×W, 1×r, 1×d
    # Check if "World" has enough: 1×W ✓, 1×r ✓, 1×d ✓
    return word_has_enough_of_each_letter(token)
```

### Scoring
Each path gets scored by:
- **Word frequency** (common words score higher)
- **Length bonus** (prefer fewer, longer tokens)
- **Fragmentation penalty** (punish too many short pieces)

## Key Implementation Details

### Data Structure
```python
words_by_length[5] = [("world", Counter({'w':1,'o':1,'r':1,'l':1,'d':1}), 6.2), ...]
```
Store words grouped by length for fast lookup.

### Search Algorithm
Use **best-first search** with priority queue:
- Always expand the highest-scoring path first  
- Stop when we have enough complete solutions
- Cache results to avoid recalculating

### Main Problems Solved

**Problem 1: Over-fragmentation**
- Algorithm broke "hello" into "h" + "e" + "l" + "l" + "o"
- **Fix**: Heavy penalties for short tokens, bonuses for long ones

**Problem 2: Fake words**
- Matched nonsense like "bnka", "adn" as valid words
- **Fix**: Higher frequency thresholds, filtered 3-letter combinations

**Problem 3: Too many similar results**  
- Showed 20+ nearly identical sentences
- **Fix**: Deduplicate based on word similarity (80% overlap threshold)

## Code Structure

### Core Classes
- **Lexicon**: Loads and filters dictionary words
- **Solver**: Handles prefix ranking and word matching  
- **CorruptionNode**: Tree node for each segmentation choice

### GUI Features
- Background threading so interface doesn't freeze
- Adjustable parameters (word frequency thresholds, penalties)
- Shows both detailed analysis and clean sentence results

## Performance
- **~3 seconds** for 80+ character strings
- **50k word dictionary** with frequency-based filtering
- **Caching** prevents recalculating same prefixes

The key insight is that **every segmentation choice creates a new, shorter string** to solve recursively. The algorithm explores all reasonable ways to make these prefix choices and ranks the complete paths by how likely they are to be real sentences.

## Sources
- Advice from my friend from UCU datascience masters program Yevhen Lisitskyi  
- Chat GPT advice 