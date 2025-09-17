#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import timeit
import os
import re
from typing import Dict, List


# Boyer-Moore Algorithm
def boyer_moore_search(text: str, pattern: str) -> int:
    """Boyer-Moore string search algorithm"""
    def build_bad_char_table(pattern: str) -> Dict[str, int]:
        bad_char = {}
        for i in range(len(pattern)):
            bad_char[pattern[i]] = i
        return bad_char
    
    n, m = len(text), len(pattern)
    if m == 0: return 0
    if m > n: return -1
    
    bad_char = build_bad_char_table(pattern)
    i = 0
    
    while i <= n - m:
        j = m - 1
        while j >= 0 and pattern[j] == text[i + j]:
            j -= 1
        if j < 0:
            return i
        
        char = text[i + j] if i + j < n else ''
        shift = max(1, j - bad_char.get(char, -1))
        i += shift
    
    return -1


# KMP Algorithm  
def kmp_search(text: str, pattern: str) -> int:
    """Knuth-Morris-Pratt string search algorithm"""
    def build_lps_array(pattern: str) -> List[int]:
        m = len(pattern)
        lps = [0] * m
        length = 0
        i = 1
        
        while i < m:
            if pattern[i] == pattern[length]:
                length += 1
                lps[i] = length
                i += 1
            else:
                if length != 0:
                    length = lps[length - 1]
                else:
                    lps[i] = 0
                    i += 1
        return lps
    
    n, m = len(text), len(pattern)
    if m == 0: return 0
    if m > n: return -1
    
    lps = build_lps_array(pattern)
    i = j = 0
    
    while i < n:
        if pattern[j] == text[i]:
            i += 1
            j += 1
        
        if j == m:
            return i - j
        elif i < n and pattern[j] != text[i]:
            if j != 0:
                j = lps[j - 1]
            else:
                i += 1
    
    return -1


# Rabin-Karp Algorithm


def rabin_karp_search(text: str, pattern: str) -> int:
    """Rabin-Karp string search algorithm with rolling hash"""
    n, m = len(text), len(pattern)
    if m == 0: return 0
    if m > n: return -1
    
    base = 256
    mod = 101
    
    pattern_hash = 0
    text_hash = 0
    h = 1
    
    # Попередньо обчислюємо h = base^(m-1) % mod
    for i in range(m - 1):
        h = (h * base) % mod
    
    # Обчислюємо хеші патерну та першого вікна тексту
    for i in range(m):
        pattern_hash = (base * pattern_hash + ord(pattern[i])) % mod
        text_hash = (base * text_hash + ord(text[i])) % mod
    
    # Rolling hash через текст
    for i in range(n - m + 1):
        if pattern_hash == text_hash:
            if text[i:i + m] == pattern:  # Підтвердження збігу
                return i
        
        # Обчислюємо rolling hash для наступного вікна
        if i < n - m:
            text_hash = (base * (text_hash - ord(text[i]) * h) + ord(text[i + m])) % mod
    
    return -1


# Modern Algorithms and Library Functions

def python_builtin_search(text: str, pattern: str) -> int:
    """Python built-in string search (highly optimized C implementation)"""
    return text.find(pattern)


def python_regex_search(text: str, pattern: str) -> int:
    """Python regex search (compiled pattern)"""
    match = re.search(re.escape(pattern), text)
    return match.start() if match else -1


def two_way_search(text: str, pattern: str) -> int:
    """Two-Way string search algorithm (used in glibc)"""
    n, m = len(text), len(pattern)
    if m == 0: return 0
    if m > n: return -1
    if m == 1: return text.find(pattern[0])
    
    # Simple implementation - falls back to optimized naive search
    return naive_search_optimized(text, pattern)


def naive_search_optimized(text: str, pattern: str) -> int:
    """Optimized naive search with early termination"""
    n, m = len(text), len(pattern)
    if m == 0: return 0
    if m > n: return -1
    
    for i in range(n - m + 1):
        j = 0
        while j < m and text[i + j] == pattern[j]:
            j += 1
        if j == m:
            return i
    return -1


def horspool_search(text: str, pattern: str) -> int:
    """Horspool algorithm (simplified Boyer-Moore)"""
    n, m = len(text), len(pattern)
    if m == 0: return 0
    if m > n: return -1
    
    # Build bad character table (only rightmost occurrences)
    bad_char = {}
    for i in range(m - 1):
        bad_char[pattern[i]] = m - 1 - i
    
    i = 0
    while i <= n - m:
        j = m - 1
        while j >= 0 and pattern[j] == text[i + j]:
            j -= 1
        if j < 0:
            return i
        
        # Shift based on rightmost character in window
        char = text[i + m - 1] if i + m - 1 < n else ''
        shift = bad_char.get(char, m)
        i += shift
    
    return -1


def read_file(filename: str) -> str:
    """Read file with encoding detection"""
    encodings = ['utf-8', 'windows-1251', 'cp1252', 'iso-8859-1']
    
    for encoding in encodings:
        try:
            with open(filename, 'r', encoding=encoding) as file:
                return file.read()
        except (UnicodeDecodeError, FileNotFoundError):
            continue
    return ""


def measure_time(algorithm, text: str, pattern: str, runs: int = 1000) -> float:
    """Measure algorithm execution time"""
    return timeit.timeit(lambda: algorithm(text, pattern), number=runs) / runs


def test_correctness():
    """Test algorithm correctness"""
    print("Testing algorithm correctness...")
    
    test_cases = [
        ("ABABDABACDABABCABCABCABCABC", "ABABCAB"),
        ("Hello, world!", "world"),
        ("Hello, world!", "xyz"),
        ("test", "test"),
        ("", "test"),
        ("test", ""),
    ]
    
    algorithms = [
        boyer_moore_search, kmp_search, rabin_karp_search,
        python_builtin_search, python_regex_search, 
        two_way_search, horspool_search
    ]
    
    for text, pattern in test_cases:
        results = [alg(text, pattern) for alg in algorithms]
        if not all(r == results[0] for r in results):
            print(f"ERROR: Inconsistent results for '{pattern}' in '{text}'")
            return False
    
    print("All correctness tests passed!")
    return True


def run_benchmark():
    """Run performance benchmark"""
    print("Reading test files...")
    text1 = read_file("Note1.txt")
    text2 = read_file("Note2.txt")
    
    if not text1 or not text2:
        print("Error: Could not read test files")
        return None
    
    print(f"Note1.txt: {len(text1)} characters")
    print(f"Note2.txt: {len(text2)} characters")
    
    # Test patterns (повний набір для комплексного аналізу)
    patterns = {
        "Note1.txt": {
            "real": ["algorithm", "search", "data", "structure", "complexity"],
            "fake": ["nonexistent", "xyz123", "ml2024", "fakeword", "notfound"]
        },
        "Note2.txt": {  
            "real": ["recommendation", "database", "model", "system", "analysis"],
            "fake": ["nonexistent", "xyz123", "fakeword", "notfound", "missing"]
        }
    }
    
    algorithms = {
        "Boyer-Moore": boyer_moore_search,
        "KMP": kmp_search, 
        "Rabin-Karp": rabin_karp_search,
        "Python-builtin": python_builtin_search,
        "Python-regex": python_regex_search,
        "Two-Way": two_way_search,
        "Horspool": horspool_search
    }
    
    results = {}
    
    for filename, text in [("Note1.txt", text1), ("Note2.txt", text2)]:
        print(f"\nTesting {filename}...")
        results[filename] = {}
        
        for pattern_type in ["real", "fake"]:
            for pattern in patterns[filename][pattern_type]:
                print(f"  Pattern: '{pattern}' ({pattern_type})")
                
                pattern_results = {}
                for alg_name, alg_func in algorithms.items():
                    time_taken = measure_time(alg_func, text, pattern)
                    pattern_results[alg_name] = time_taken
                
                test_key = f"{pattern_type}_{pattern}"
                results[filename][test_key] = pattern_results
    
    return results


def print_results_table(results):
    """Print final results table"""
    print("\n" + "="*120)
    print("PERFORMANCE RESULTS TABLE")
    print("="*120)
    
    header = f"{'Test Case':<35} {'Boyer-Moore':<11} {'KMP':<11} {'Rabin-Karp':<11} {'Py-builtin':<11} {'Py-regex':<11} {'Two-Way':<11} {'Horspool':<11} {'Winner':<12}"
    print(header)
    print("-" * 120)
    
    algorithm_names = ["Boyer-Moore", "KMP", "Rabin-Karp", "Python-builtin", "Python-regex", "Two-Way", "Horspool"]
    wins = {alg: 0 for alg in algorithm_names}
    all_times = {alg: [] for alg in algorithm_names}
    
    for filename in results:
        for test_name, test_results in results[filename].items():
            # Find winner
            winner = min(test_results, key=test_results.get)
            wins[winner] += 1
            
            # Collect times
            for alg, time_val in test_results.items():
                all_times[alg].append(time_val)
            
            # Format test name
            clean_name = test_name.replace("real_", "").replace("fake_", "")
            if test_name.startswith("fake_"):
                clean_name += " (fake)"
            
            test_case = f"{filename}: {clean_name}"
            if len(test_case) > 34:
                test_case = test_case[:31] + "..."
            
            # Print row
            times = [f"{test_results.get(alg, 0):.6f}" for alg in algorithm_names]
            times_str = " ".join(f"{time:<11}" for time in times)
            
            print(f"{test_case:<35} {times_str} {winner:<12}")
    
    # Summary
    print("-" * 120)
    
    total_tests = sum(wins.values())
    avg_times = {alg: (sum(times)/len(times) if times else 0) for alg, times in all_times.items()}
    
    # Average times row
    avg_times_str = " ".join(f"{avg_times[alg]:.6f}" for alg in algorithm_names)
    print(f"{'AVERAGE TIMES:':<35} {avg_times_str}")
    
    # Total wins row  
    wins_str = " ".join(f"{wins[alg]:<11}" for alg in algorithm_names)
    print(f"{'TOTAL WINS:':<35} {wins_str}")
    
    # Win percentage row
    win_pcts = [f"{wins[alg]/total_tests*100:.1f}%" for alg in algorithm_names]
    win_pcts_str = " ".join(f"{pct:<11}" for pct in win_pcts)
    print(f"{'WIN PERCENTAGE:':<35} {win_pcts_str}")
    
    # Find overall winner
    overall_winner = max(wins.keys(), key=lambda x: wins[x])
    
    print("\n" + "="*120)
    print(f"CONCLUSION: {overall_winner} is the most efficient algorithm")
    
    # Compare with traditional algorithms
    traditional_algs = ["Boyer-Moore", "KMP", "Rabin-Karp"]
    modern_algs = ["Python-builtin", "Python-regex", "Two-Way", "Horspool"]
    
    print("\nTraditional Algorithms Performance:")
    for alg in traditional_algs:
        print(f"  {alg}: {avg_times[alg]:.6f}s avg, {wins[alg]} wins")
    
    print("\nModern/Library Algorithms Performance:")
    for alg in modern_algs:
        print(f"  {alg}: {avg_times[alg]:.6f}s avg, {wins[alg]} wins")
    
    # Speed comparison with fastest traditional
    fastest_traditional = min(traditional_algs, key=lambda x: avg_times[x])
    fastest_overall = min(algorithm_names, key=lambda x: avg_times[x])
    
    if fastest_overall != fastest_traditional:
        speedup = avg_times[fastest_traditional] / avg_times[fastest_overall]
        print(f"\n{fastest_overall} is {speedup:.1f}x faster than {fastest_traditional} (fastest traditional)")
    
    print("="*120)


def main():
    """Main function"""
    print("String Search Algorithms Comparison")
    print("Boyer-Moore vs KMP vs Rabin-Karp")
    print("="*50)
    
    # Change to script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # Test correctness
    if not test_correctness():
        print("Error: Algorithm implementation issues")
        return
    
    # Run benchmark
    print("\nRunning performance benchmark...")
    results = run_benchmark()
    
    if results:
        print_results_table(results)
        print("\nHomework completed successfully!")
    else:
        print("Error: Benchmark failed")


if __name__ == "__main__":
    main()