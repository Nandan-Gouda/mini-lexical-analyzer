# Design and Implementation of a Mini Lexical Analyzer Using Python

## Project introduction

This project is a small web-based lexical analyzer built with Python and
Streamlit. It accepts source code, recognizes lexemes shared by common
programming languages, classifies them, reports unsupported characters, and
exports recognized tokens as CSV.

## Problem statement

Compilers need to turn a raw source-character stream into a sequence of tokens
before syntax analysis can begin. This project demonstrates that first
compiler phase and its connection to regular expressions, regular languages,
and finite automata.

## Objectives

- Implement token recognition separately from the web interface.
- Classify keywords, identifiers, built-in callable names, numbers, strings,
  operators, delimiters, and comments.
- Preserve line numbers and report invalid input with source locations.
- Demonstrate longest-match recognition for multi-character operators.
- Present token statistics, a structured table, and downloadable CSV output.

## Technologies

- Python 3.10 or later
- Streamlit for the web interface
- Python `re` module for regular-expression matching
- Pandas for table presentation and CSV generation
- `unittest` for automated tests

## Folder structure

```text
Mini_Lexical_Analyzer/
├── app.py
├── lexer.py
├── requirements.txt
├── README.md
├── samples/
│   ├── 01_variable_declarations.py
│   ├── 02_arithmetic_operations.py
│   ├── 03_conditional_statements.py
│   ├── 04_loops.py
│   ├── 05_string_literals.py
│   ├── 06_floating_point_numbers.py
│   ├── 07_comments.py
│   ├── 08_comparison_operators.py
│   ├── 09_invalid_characters.py
│   ├── 10_multiple_lines.py
│   ├── 11_cpp_class.cpp
│   ├── 12_c_arithmetic.c
│   ├── 13_java_class.java
│   ├── 14_javascript_async.js
│   ├── 15_csharp_class.cs
│   ├── 16_go_program.go
│   ├── 17_rust_program.rs
│   └── 18_swift_program.swift
└── tests/
    └── test_lexer.py
```

## Installation

1. Install Python 3.10 or later and open this folder in VS Code.
2. Open the VS Code terminal in `Mini_Lexical_Analyzer`.
3. Optionally create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

4. Install the project dependencies:

   ```powershell
   py -m pip install -r requirements.txt
   ```

## Run the application

From the project directory, run:

```powershell
streamlit run app.py
```

Streamlit prints a local URL (normally `http://localhost:8501`). Open it in a
browser. Choose and load a sample or enter source code, then select **Analyze
Code**. Use **Clear** to reset the input and results. When tokens exist, use
**Download tokens as CSV** to save their lexeme, category, and line.

## Run tests

From the project directory:

```powershell
py -m unittest discover -s tests -v
```

## Features

- Source-code input with sample loading and reset controls.
- Token types: keywords, identifiers, built-in callable names, integers,
  floating-point numbers, strings, operators, delimiters, and comments.
- Accurate one-based line numbers and lexical errors with line and column.
- Token count by category, results table, and CSV download.
- Longest-match recognition of operators such as `==`, `!=`, `>=`, `<=`,
  `//`, `**`, `+=`, and `:=`.
- Empty input is handled without crashing.

## Supported language subset and limitations

The lexer recognizes Unicode identifiers, decimal, hexadecimal, binary, octal,
and scientific numbers, quoted strings and character literals, line and block
comments, C/C++ preprocessor directives, common keywords, built-in callable
names, operators, and punctuation delimiters. It is language-neutral but does
not validate a specific language's grammar or implement every tokenizer feature.
Language-specific syntax and dialect extensions may require additional rules.
It does not build an explicit DFA or execute source code.

## Sample programs and expected observations

Load any of the eighteen files from the app's sample selector:

| Sample | Expected observation |
|---|---|
| `01_variable_declarations.py` | `name` and `age` are identifiers; quoted text is a string; `print` is a built-in function. |
| `02_arithmetic_operations.py` | `+`, `%`, and `**` are operators; `**` is one token. |
| `03_conditional_statements.py` | `if` and `else` are keywords; `>=` is one operator. |
| `04_loops.py` | `for` and `in` are keywords; `+=` is one operator; `range` is a built-in function. |
| `05_string_literals.py` | Both quote styles and an escaped quote are recognized as strings. |
| `06_floating_point_numbers.py` | `12.50`, `.08`, and `1.2e3` are floats. |
| `07_comments.py` | Both full-line and inline `#` comments appear as comment tokens. |
| `08_comparison_operators.py` | `==`, `!=`, `<=`, and `>=` are each single operator tokens. |
| `09_invalid_characters.py` | The unsupported `@` and `€` are reported with line and column; scanning continues. |
| `10_multiple_lines.py` | Tokens on later source lines show their correct one-based line numbers. |
| `11_cpp_class.cpp` | C++ keywords, `#include` directives, class delimiters, strings, and operators are recognized. |
| `12_c_arithmetic.c` | C keywords, integer/character literals, comments, delimiters, and arithmetic operators are recognized. |
| `13_java_class.java` | Java keywords and types, string literals, method calls, and `public`/`private` modifiers are recognized. |
| `14_javascript_async.js` | JavaScript keywords, template-compatible text, async functions, and arrow operators are recognized. |
| `15_csharp_class.cs` | C# keywords, strings, decimal literals, `var`, and interpolated text are recognized. |
| `16_go_program.go` | Go keywords, package/import declarations, identifiers, integers, and function syntax are recognized. |
| `17_rust_program.rs` | Rust types, function syntax, string literals, integers, and the `println!` identifier are recognized. |
| `18_swift_program.swift` | Swift structures, `let`/`var`, types, interpolated strings, and function calls are recognized. |

For example, analyzing `count = 7` produces `count / Identifier / 1`,
`= / Operator / 1`, and `7 / Integer / 1`, with a total of three tokens and no
lexical errors.

## Beginner's guide to the implementation

1. `lexer.py` defines `Token` and `LexicalError` records and compiles ordered
   regular-expression alternatives.
2. `tokenize()` walks the source from left to right. Whitespace updates the
   source location; a regex match consumes the next lexeme; an unmatched
   character becomes a lexical error and scanning continues.
3. The matched category is classified. Identifier-shaped lexemes are checked
   against Python keywords and built-in callable names before being labeled
   ordinary identifiers.
4. `app.py` calls the lexer, turns results into Pandas tables, calculates
   category counts, and offers a CSV download.
5. Multi-character operators appear before their shorter prefixes in the
   operator expression, preserving longest-match behavior.

## Theory of Computation connection

- **Lexical analysis** groups source characters into tokens; it is the first
  phase of a conventional compiler.
- A **token** is a class/category, a **lexeme** is the matched text, and a
  **pattern** defines which text belongs to a token class.
- **Regular expressions** describe regular languages. The patterns in this
  project describe the regular token classes it recognizes.
- A **finite automaton**, such as a DFA, recognizes a regular language by
  changing state for each input character. The regular-expression matching in
  this project is theoretically equivalent in expressive power for these
  token patterns. Python's `re` engine performs matching; the application
  does not explicitly construct or display a DFA.
- The parser in a larger compiler would consume these tokens and validate
  grammatical structure. This project focuses on the lexer phase.

## College mini-project report content

### Abstract

The Mini Lexical Analyzer is a Python application that demonstrates the
lexical-analysis phase of compiler design. It accepts source text and uses
regular expressions to recognize tokens, classify token categories, record
line numbers, and report unsupported characters. A Streamlit interface
presents results and statistics and exports tokens as CSV. The work connects
practical pattern matching with regular languages and finite automata.

### Introduction

Before a compiler checks the grammatical structure of a program, it scans
characters and groups them into tokens. This project implements a compact
lexer for a useful Python-like subset. It is designed as a teaching aid and
does not attempt to parse or execute the submitted code.

### Proposed system and methodology

The system has two modules. The lexer module holds the patterns and scanning
logic; the Streamlit module gathers input and displays the output. At each
source position, the scanner skips whitespace or matches the next token
pattern. It prioritizes longer operators, then classifies identifiers using
the language keyword list and Python's built-in callable names. If no pattern
matches, it records a lexical error with a line and column and proceeds.

### Theory and design

Token patterns such as identifier names and decimal numbers are regular
languages and can be recognized by finite automata. Regex provides a concise
implementation notation for these patterns. The analyzer implements the
matching behavior with Python's `re` module and does not manually generate a
DFA. Tokenization is the lexical phase; syntax analysis is outside the scope.

### Testing and results

Ten bundled programs exercise declarations, arithmetic, conditionals, loops,
strings, floats, comments, comparisons, invalid characters, and multiple
lines. Unit tests additionally verify longest-match operators, keyword and
built-in classification, errors, line locations, escaped strings, and empty
input. The expected behavior for each sample is listed above.

### Conclusion

The project demonstrates how regular-expression patterns can be used to
recognize regular token classes in a compiler front end. It keeps scanning
logic separate from presentation, provides useful error locations, and
offers an interactive way to inspect tokens.

### Future enhancements

- Add indentation, hexadecimal, binary, and triple-quoted string tokens.
- Support configurable language keyword sets and user-defined operators.
- Display a DFA state diagram for selected token patterns.
- Add syntax analysis and a token-stream JSON export.
- Provide downloadable error reports and richer source highlighting.

## Viva questions and answers

1. **What is lexical analysis?**  
   It is the compiler phase that converts source characters into a sequence
   of categorized tokens.
2. **What is a token?**  
   A token is a category such as identifier, keyword, integer, or operator.
3. **What is a lexeme?**  
   A lexeme is the exact source substring that matches a token, such as
   `total` for an identifier.
4. **What is a pattern?**  
   A pattern is a rule describing the lexemes that belong to a token category.
5. **How are regular expressions used here?**  
   They describe and match the token forms while the scanner moves through the
   source text.
6. **What is a DFA?**  
   A deterministic finite automaton is a finite-state machine with exactly
   one next state for each state/input-symbol pair; it recognizes regular
   languages.
7. **What is the connection between regex and DFA?**  
   Regular expressions and finite automata have equivalent expressive power
   for regular languages. The application uses regex matching rather than
   constructing the DFA explicitly.
8. **Why are longer operators matched first?**  
   So a lexeme such as `==` is consumed as one token rather than two `=` tokens.
9. **How are keywords distinguished from identifiers?**  
   The identifier pattern first matches the name, then the lexer checks it
   against Python's keyword list.
10. **Why classify `print` separately?**  
    It is a built-in callable name, not a reserved Python keyword.
11. **What happens when an unsupported character is found?**  
    The lexer records its text, line, and column, then continues scanning.
12. **Does this project parse or execute Python?**  
    No. It recognizes tokens in a documented subset and does not validate
    complete syntax or run the input.
13. **What role does Pandas play?**  
    It formats token and error records as tables and generates CSV content.
14. **What is a compiler's next phase after lexical analysis?**  
    Syntax analysis (parsing), which checks the token sequence against a
    grammar.
