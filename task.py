import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import sys
from io import StringIO
from collections import Counter, defaultdict
from typing import List, Tuple, Dict, Optional
from wordfreq import top_n_list, zipf_frequency
import math

class CorruptionSolverGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Word Corruption Solver v1.0")
        self.root.geometry("1000x700")
        self.root.minsize(800, 600)
        
        # Global variables with defaults
        self.vars = {
            'prefix_limit': tk.IntVar(value=4),
            'min_zipf': tk.DoubleVar(value=3.5),
            'max_words': tk.IntVar(value=50000),
            'max_prefix': tk.IntVar(value=20),
            'min_word_length': tk.IntVar(value=3),
            'match_words_per_token': tk.IntVar(value=3),
            'fragmentation_penalty': tk.DoubleVar(value=0.3),
            'max_results': tk.IntVar(value=3)
        }
        
        self.lexicon = None
        self.solver = None
        self.is_running = False
        
        self.create_widgets()
        
    def create_widgets(self):
        # Create notebook for tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Main tab
        main_frame = ttk.Frame(notebook)
        notebook.add(main_frame, text="Solve Corruption")
        
        # Settings tab
        settings_frame = ttk.Frame(notebook)
        notebook.add(settings_frame, text="Global Variables")
        
        self.create_main_tab(main_frame)
        self.create_settings_tab(settings_frame)
        
    def create_main_tab(self, parent):
        # Input section
        input_frame = ttk.LabelFrame(parent, text="Input", padding=10)
        input_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Label(input_frame, text="Corrupted String:").pack(anchor='w')
        self.input_entry = tk.Entry(input_frame, font=('Consolas', 12))
        self.input_entry.pack(fill='x', pady=5)
        self.input_entry.insert(0, "O**lhW*lr*")
        
        # Control buttons
        button_frame = ttk.Frame(input_frame)
        button_frame.pack(fill='x', pady=5)
        
        self.solve_btn = ttk.Button(button_frame, text="🔍 Solve Corruption", command=self.solve_corruption)
        self.solve_btn.pack(side='left', padx=5)
        
        self.clear_btn = ttk.Button(button_frame, text="🗑️ Clear Output", command=self.clear_output)
        self.clear_btn.pack(side='left', padx=5)
        
        self.save_btn = ttk.Button(button_frame, text="💾 Save Results", command=self.save_results)
        self.save_btn.pack(side='left', padx=5)
        
        self.load_btn = ttk.Button(button_frame, text="📁 Load Example", command=self.load_example)
        self.load_btn.pack(side='left', padx=5)
        
        # Progress bar
        self.progress = ttk.Progressbar(input_frame, mode='indeterminate')
        self.progress.pack(fill='x', pady=5)
        
        # Status
        self.status_label = ttk.Label(input_frame, text="Ready")
        self.status_label.pack(anchor='w')
        
        # Output section
        output_frame = ttk.LabelFrame(parent, text="Results", padding=10)
        output_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Create notebook for output tabs
        output_notebook = ttk.Notebook(output_frame)
        output_notebook.pack(fill='both', expand=True)
        
        # Raw output tab
        raw_frame = ttk.Frame(output_notebook)
        output_notebook.add(raw_frame, text="Detailed Analysis")
        
        self.output_text = scrolledtext.ScrolledText(raw_frame, wrap=tk.WORD, font=('Consolas', 10))
        self.output_text.pack(fill='both', expand=True)
        
        # Sentences tab
        sentences_frame = ttk.Frame(output_notebook)
        output_notebook.add(sentences_frame, text="Best Sentences")
        
        self.sentences_text = scrolledtext.ScrolledText(sentences_frame, wrap=tk.WORD, font=('Arial', 11))
        self.sentences_text.pack(fill='both', expand=True)
        
    def create_settings_tab(self, parent):
        # Create scrollable frame
        canvas = tk.Canvas(parent)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Settings sections
        lexicon_frame = ttk.LabelFrame(scrollable_frame, text="Lexicon Settings", padding=10)
        lexicon_frame.pack(fill='x', padx=10, pady=5)
        
        self.create_setting(lexicon_frame, "Minimum Zipf Score:", self.vars['min_zipf'], 
                           "Minimum word frequency score (higher = more common words only)")
        self.create_setting(lexicon_frame, "Max Words:", self.vars['max_words'], 
                           "Maximum number of words to load in dictionary")
        self.create_setting(lexicon_frame, "Min Word Length:", self.vars['min_word_length'], 
                           "Minimum length for valid words (excluding common short words)")
        
        algorithm_frame = ttk.LabelFrame(scrollable_frame, text="Algorithm Settings", padding=10)
        algorithm_frame.pack(fill='x', padx=10, pady=5)
        
        self.create_setting(algorithm_frame, "Prefix Limit:", self.vars['prefix_limit'], 
                           "Number of candidate prefixes to consider at each step")
        self.create_setting(algorithm_frame, "Max Prefix Length:", self.vars['max_prefix'], 
                           "Maximum length of prefixes to try")
        self.create_setting(algorithm_frame, "Word Matches Per Token:", self.vars['match_words_per_token'], 
                           "Number of word matches to show per token")
        self.create_setting(algorithm_frame, "Fragmentation Penalty:", self.vars['fragmentation_penalty'], 
                           "Penalty for breaking into many small tokens")
        
        output_frame = ttk.LabelFrame(scrollable_frame, text="Output Settings", padding=10)
        output_frame.pack(fill='x', padx=10, pady=5)
        
        self.create_setting(output_frame, "Max Results:", self.vars['max_results'], 
                           "Maximum number of results to show per root token")
        
        # Control buttons
        control_frame = ttk.Frame(scrollable_frame)
        control_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Button(control_frame, text="🔄 Reset to Defaults", command=self.reset_defaults).pack(side='left', padx=5)
        ttk.Button(control_frame, text="💾 Save Settings", command=self.save_settings).pack(side='left', padx=5)
        ttk.Button(control_frame, text="📁 Load Settings", command=self.load_settings).pack(side='left', padx=5)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
    def create_setting(self, parent, label, var, tooltip):
        frame = ttk.Frame(parent)
        frame.pack(fill='x', pady=2)
        
        ttk.Label(frame, text=label, width=25).pack(side='left')
        
        if isinstance(var, tk.DoubleVar):
            entry = ttk.Entry(frame, textvariable=var, width=10)
        else:
            entry = ttk.Entry(frame, textvariable=var, width=10)
        
        entry.pack(side='left', padx=5)
        
        # Tooltip
        ttk.Label(frame, text=f"({tooltip})", foreground='gray').pack(side='left', padx=5)
        
    def solve_corruption(self):
        if self.is_running:
            return
            
        corrupted = self.input_entry.get().strip()
        if not corrupted:
            messagebox.showwarning("Warning", "Please enter a corrupted string to solve.")
            return
        
        self.is_running = True
        self.solve_btn.config(state='disabled', text="⏳ Solving...")
        self.progress.start()
        self.status_label.config(text="Initializing...")
        
        # Run in separate thread to prevent GUI freezing
        thread = threading.Thread(target=self._solve_worker, args=(corrupted,))
        thread.daemon = True
        thread.start()
        
    def _solve_worker(self, corrupted):
        try:
            # Redirect stdout to capture output
            old_stdout = sys.stdout
            sys.stdout = output_buffer = StringIO()
            
            # Update status
            self.root.after(0, lambda: self.status_label.config(text="Building lexicon..."))
            
            # Create solver with current settings
            lexicon = self.create_lexicon()
            solver = self.create_solver(lexicon)
            
            self.root.after(0, lambda: self.status_label.config(text="Finding paths..."))
            
            # Solve the corruption
            root = CorruptionNode(corrupted, solver, pick_words=True)
            root.expand()
            
            self.root.after(0, lambda: self.status_label.config(text="Generating results..."))
            
            paths_per_root = root.collect_paths_per_root(k=self.vars['max_results'].get())
            
            # Generate output
            output_lines = [f"Solving corruption: {corrupted}\n"]
            sentences_lines = []
            
            if paths_per_root:
                output_lines.append("\nPaths by root token:")
                for root_token, paths in paths_per_root.items():
                    output_lines.append(f"\nRoot: '{root_token}'")
                    for i, (path, score) in enumerate(paths, 1):
                        output_lines.append(f"  {i}. Path ({len(path)} tokens): {' | '.join(path)}")
                        output_lines.append(f"     Score: {score:.2f}")
                        
                        output_lines.append("     Word matches:")
                        for token in path:
                            matches = solver.match_words(token)
                            if matches:
                                output_lines.append(f"       {token} → {', '.join(matches[:3])}")
                            else:
                                output_lines.append(f"       {token} → (no matches) ⚠️")
                
                # Best overall sentences
                all_sentences = []
                for root_token, paths in paths_per_root.items():
                    for path, score in paths:
                        sentence_words = []
                        total_confidence = 0
                        
                        for token in path:
                            matches = solver.match_words(token)
                            if matches:
                                sentence_words.append(matches[0])
                                total_confidence += 1
                            else:
                                sentence_words.append(f"[{token}]")
                        
                        sentence = ' '.join(sentence_words)
                        confidence = total_confidence / len(path) if path else 0
                        all_sentences.append((sentence, score, confidence, len(path)))
                
                # Best path from each root (deduplicated)
                sentences_lines.append("\n" + "="*50)
                sentences_lines.append("BEST PATH FROM EACH ROOT:")
                sentences_lines.append("="*50 + "\n")
                
                best_per_root = {}
                for root_token, paths in paths_per_root.items():
                    if paths:
                        best_path, best_score = paths[0]  # First is best scored
                        sentence_words = []
                        total_confidence = 0
                        
                        for token in best_path:
                            matches = solver.match_words(token)
                            if matches:
                                sentence_words.append(matches[0])
                                total_confidence += 1
                            else:
                                sentence_words.append(f"[{token}]")
                        
                        sentence = ' '.join(sentence_words)
                        confidence = total_confidence / len(best_path) if best_path else 0
                        best_per_root[root_token] = (sentence, best_score, confidence, len(best_path))
                
                # Sort roots by their best score
                sorted_roots = sorted(best_per_root.items(), key=lambda x: x[1][1], reverse=True)
                
                for i, (root_token, (sentence, score, confidence, length)) in enumerate(sorted_roots, 1):
                    sentences_lines.append(f"{i}. [Root: {root_token}] {sentence}")
                    sentences_lines.append(f"   (Score: {score:.1f}, Confidence: {confidence:.1%}, Tokens: {length})\n")
                
                # Deduplicate similar sentences
                def sentences_similar(s1, s2, threshold=0.8):
                    words1 = set(s1.lower().split())
                    words2 = set(s2.lower().split())
                    if not words1 or not words2:
                        return False
                    intersection = words1.intersection(words2)
                    union = words1.union(words2)
                    return len(intersection) / len(union) >= threshold
                
                # Collect unique sentences only
                unique_sentences = []
                for sentence, score, confidence, length in all_sentences:
                    is_similar = False
                    for unique_sentence, _, _, _ in unique_sentences:
                        if sentences_similar(sentence, unique_sentence):
                            is_similar = True
                            break
                    if not is_similar:
                        unique_sentences.append((sentence, score, confidence, length))
                
                # Overall best unique sentences
                sentences_lines.append("\n" + "="*50)
                sentences_lines.append("TOP UNIQUE INTERPRETATIONS:")
                sentences_lines.append("="*50 + "\n")
                
                for i, (sentence, score, confidence, length) in enumerate(unique_sentences[:5], 1):
                    # Find which root this came from
                    root_source = "Unknown"
                    for root_token, paths in paths_per_root.items():
                        for path, path_score in paths:
                            path_sentence_words = []
                            for token in path:
                                matches = solver.match_words(token)
                                if matches:
                                    path_sentence_words.append(matches[0])
                                else:
                                    path_sentence_words.append(f"[{token}]")
                            
                            path_sentence = ' '.join(path_sentence_words)
                            if sentences_similar(path_sentence, sentence, 0.9) and abs(path_score - score) < 0.1:
                                root_source = root_token
                                break
                        if root_source != "Unknown":
                            break
                    
                    sentences_lines.append(f"{i}. {sentence}")
                    sentences_lines.append(f"   (Root: {root_source}, Score: {score:.1f}, Confidence: {confidence:.1%})\n")
                
            else:
                output_lines.append("\n⚠️ No valid paths found! Try adjusting the global variables.")
                sentences_lines.append("No sentences could be generated.")
            
            # Restore stdout
            sys.stdout = old_stdout
            
            # Update GUI in main thread
            self.root.after(0, lambda: self._update_results('\n'.join(output_lines), '\n'.join(sentences_lines)))
            
        except Exception as e:
            sys.stdout = old_stdout
            error_msg = f"Error occurred: {str(e)}"
            self.root.after(0, lambda: self._show_error(error_msg))
        
        finally:
            self.root.after(0, self._solve_finished)
            
    def _update_results(self, output_text, sentences_text):
        self.output_text.delete(1.0, tk.END)
        self.output_text.insert(1.0, output_text)
        
        self.sentences_text.delete(1.0, tk.END)
        self.sentences_text.insert(1.0, sentences_text)
        
        self.status_label.config(text="✅ Solving completed successfully!")
        
    def _show_error(self, error_msg):
        messagebox.showerror("Error", error_msg)
        self.status_label.config(text="❌ Error occurred during solving")
        
    def _solve_finished(self):
        self.is_running = False
        self.solve_btn.config(state='normal', text="🔍 Solve Corruption")
        self.progress.stop()
        
    def create_lexicon(self):
        return Lexicon(
            min_zipf=self.vars['min_zipf'].get(),
            max_words=self.vars['max_words'].get()
        )
        
    def create_solver(self, lexicon):
        return Solver(lexicon)
        
    def clear_output(self):
        self.output_text.delete(1.0, tk.END)
        self.sentences_text.delete(1.0, tk.END)
        self.status_label.config(text="Output cleared")
        
    def save_results(self):
        output_content = self.output_text.get(1.0, tk.END)
        sentences_content = self.sentences_text.get(1.0, tk.END)
        
        if not output_content.strip() and not sentences_content.strip():
            messagebox.showwarning("Warning", "No results to save.")
            return
            
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write("=== DETAILED ANALYSIS ===\n")
                    f.write(output_content)
                    f.write("\n\n=== BEST SENTENCES ===\n")
                    f.write(sentences_content)
                
                self.status_label.config(text=f"Results saved to {filename}")
                messagebox.showinfo("Success", f"Results saved successfully to:\n{filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file:\n{str(e)}")
                
    def load_example(self):
        examples = [
            "O**lhW*lr*",
            "H***oW*r*d",
            "T**si*a**mpl*",
            "Th*qu**kbr**nf*xj***ov*rth*l**yd*g",
            "A***ew*sbeginningt*g*tv***tried*fs***ing*y*e*srtseionthebnkaadnofvhaingntohnigtod*"
        ]
        
        example = tk.StringVar()
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Load Example")
        dialog.geometry("500x300")
        dialog.resizable(False, False)
        
        ttk.Label(dialog, text="Select an example corrupted string:").pack(pady=10)
        
        for ex in examples:
            ttk.Radiobutton(dialog, text=ex, variable=example, value=ex).pack(anchor='w', padx=20, pady=2)
        
        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=20)
        
        def load_selected():
            if example.get():
                self.input_entry.delete(0, tk.END)
                self.input_entry.insert(0, example.get())
                dialog.destroy()
            else:
                messagebox.showwarning("Warning", "Please select an example.")
                
        ttk.Button(button_frame, text="Load", command=load_selected).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side='left', padx=5)
        
    def reset_defaults(self):
        self.vars['prefix_limit'].set(4)
        self.vars['min_zipf'].set(3.5)
        self.vars['max_words'].set(50000)
        self.vars['max_prefix'].set(20)
        self.vars['min_word_length'].set(3)
        self.vars['match_words_per_token'].set(3)
        self.vars['fragmentation_penalty'].set(0.3)
        self.vars['max_results'].set(3)
        self.status_label.config(text="Settings reset to defaults")
        
    def save_settings(self):
        filename = filedialog.asksaveasfilename(
            defaultextension=".cfg",
            filetypes=[("Config files", "*.cfg"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w') as f:
                    for key, var in self.vars.items():
                        f.write(f"{key}={var.get()}\n")
                messagebox.showinfo("Success", "Settings saved successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save settings:\n{str(e)}")
                
    def load_settings(self):
        filename = filedialog.askopenfilename(
            filetypes=[("Config files", "*.cfg"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'r') as f:
                    for line in f:
                        if '=' in line:
                            key, value = line.strip().split('=', 1)
                            if key in self.vars:
                                self.vars[key].set(float(value) if '.' in value else int(value))
                messagebox.showinfo("Success", "Settings loaded successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load settings:\n{str(e)}")

# Include the core solving classes here (simplified for space)
class Lexicon:
    def __init__(self, min_zipf: float = 3.5, max_words: int = 50000):
        self.words_by_length: Dict[int, List[Tuple[str, Counter, float]]] = defaultdict(list)
        self.common_short_words = {'a', 'i', 'is', 'in', 'it', 'of', 'to', 'or', 'so', 'we', 'he', 'me', 'my', 'no', 'on', 'up', 'am', 'an', 'as', 'at', 'be', 'by', 'do', 'go', 'if', 'oh', 'us'}
        self._build_lexicon(min_zipf, max_words)
    
    def _is_valid_word(self, word: str, score: float) -> bool:
        if len(word) < 3:
            return word in self.common_short_words and score > 4.0
        if word.count(word[0]) == len(word):
            return False
        if len(word) == 3 and score < 4.0:
            return False
        return True
    
    def _build_lexicon(self, min_zipf: float, max_words: int):
        word_count = 0
        for word in top_n_list("en", max_words * 2):
            if word_count >= max_words:
                break
            if not word.isalpha():
                continue
            word_lower = word.lower()
            score = zipf_frequency(word_lower, "en")
            if score < min_zipf:
                continue
            if not self._is_valid_word(word_lower, score):
                continue
            word_counter = Counter(word_lower)
            self.words_by_length[len(word_lower)].append((word_lower, word_counter, score))
            word_count += 1
        
        for length in self.words_by_length:
            self.words_by_length[length].sort(key=lambda x: x[2], reverse=True)

class Solver:
    def __init__(self, lexicon: Lexicon):
        self.lexicon = lexicon
        self._prefix_cache: Dict[Tuple[str, int], List[Tuple[str, float, int]]] = {}
        self._word_match_cache: Dict[str, List[str]] = {}
        self._known_char_cache: Dict[str, Counter] = {}
    
    def _get_known_chars(self, token: str) -> Counter:
        if token not in self._known_char_cache:
            self._known_char_cache[token] = Counter(ch for ch in token if ch != '*')
        return self._known_char_cache[token]
    
    def _calculate_token_score(self, token: str, base_score: float, count: int) -> float:
        length_bonus = math.log(len(token)) if len(token) > 1 else 0
        if len(token) <= 2 and token not in self.lexicon.common_short_words:
            base_score *= 0.1
        elif len(token) == 3:
            base_score *= 0.5
        if len(token) >= 6:
            base_score *= 1.5
        elif len(token) >= 4:
            base_score *= 1.2
        if count < 3:
            base_score *= 1.1
        return base_score + length_bonus
    
    def rank_prefixes(self, corrupted: str, max_prefix: int = 20) -> List[Tuple[str, float, int]]:
        cache_key = (corrupted.lower(), max_prefix)
        if cache_key in self._prefix_cache:
            return self._prefix_cache[cache_key]
        
        s = corrupted.lower()
        L = min(len(s), max_prefix)
        results: List[Tuple[str, float, int]] = []
        
        for n in range(1, L + 1):
            token = s[:n]
            if len(token) <= 2 and token not in self.lexicon.common_short_words:
                continue
            
            known = self._get_known_chars(token)
            total_score = 0.0
            count = 0
            
            for word, word_counter, score in self.lexicon.words_by_length.get(n, []):
                if all(word_counter[ch] >= known[ch] for ch in known):
                    total_score += score
                    count += 1
            
            if count:
                adjusted_score = self._calculate_token_score(token, total_score, count)
                results.append((token, adjusted_score, count))
        
        results.sort(key=lambda x: x[1], reverse=True)
        result = results[:4]  # PREFIX_LIMIT
        self._prefix_cache[cache_key] = result
        return result
    
    def match_words(self, token: str, top_k: int = 3) -> List[str]:
        if token in self._word_match_cache:
            return self._word_match_cache[token]
        
        n = len(token)
        known = self._get_known_chars(token)
        candidates: List[str] = []
        
        for word, word_counter, score in self.lexicon.words_by_length.get(n, []):
            if len(candidates) >= top_k:
                break
            if all(word_counter[ch] >= known[ch] for ch in known):
                candidates.append(word)
        
        self._word_match_cache[token] = candidates
        return candidates

class CorruptionNode:
    def __init__(self, remaining: str, solver: Solver, chunk: Optional[str] = None, 
                 score: float = 0.0, freq: int = 0, path_length: int = 0, pick_words: bool = False):
        self.remaining = remaining.lower()
        self.solver = solver
        self.chunk = chunk
        self.score = score
        self.freq = freq
        self.path_length = path_length
        self.pick_words = pick_words
        self.next: Optional[List['CorruptionNode']] = None
        self._matched_words: Optional[List[str]] = None
    
    def expand(self):
        if self.next is not None or not self.remaining:
            return
        
        self.next = []
        for token, token_score, count in self.solver.rank_prefixes(self.remaining):
            tail = self.remaining[len(token):]
            path_score = token_score - (self.path_length * 0.3)  # fragmentation penalty
            
            child = CorruptionNode(
                tail, self.solver, chunk=token, score=path_score, 
                freq=count, path_length=self.path_length + 1, pick_words=self.pick_words
            )
            self.next.append(child)
    
    def collect_paths_per_root(self, k: int = 2) -> Dict[str, List[Tuple[List[str], float]]]:
        if not self.next:
            return {}
        
        paths_per_root = {}
        
        for root_child in self.next:
            root_token = root_child.chunk
            if not root_token:
                continue
                
            import heapq
            heap = [(-root_child.score, [root_token], root_child)]
            completed_paths = []
            
            while heap and len(completed_paths) < k * 2:
                neg_score, path, node = heapq.heappop(heap)
                
                if not node.remaining:
                    completed_paths.append((path, -neg_score))
                    continue
                
                node.expand()
                if node.next:
                    for child in node.next:
                        new_path = path + [child.chunk] if child.chunk else path
                        new_score = -neg_score + child.score
                        heapq.heappush(heap, (-new_score, new_path, child))
            
            completed_paths.sort(key=lambda x: x[1], reverse=True)
            paths_per_root[root_token] = completed_paths[:k]
        
        return paths_per_root

def main():
    root = tk.Tk()
    CorruptionSolverGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()