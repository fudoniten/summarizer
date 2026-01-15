# Summarizer

A command-line tool for summarizing text documents using local Large Language Models (LLMs) via Ollama and LangChain.

## Features

- **Local LLM Support**: Uses Ollama for local, private text summarization
- **Multiple Strategies**: Choose between `map_reduce` (parallel) or `refine` (sequential) summarization approaches
- **Flexible Instructions**: Provide custom summarization instructions inline or from files
- **Chunked Processing**: Automatically splits large documents into manageable chunks
- **Configurable Context Window**: Adjust the LLM context window size for your needs
- **Proper Logging**: Structured logging with configurable verbosity levels
- **Security**: Built-in input validation to prevent prompt injection attacks
- **Type Safety**: Full type hints for better code maintainability

## Prerequisites

- Python 3.8 or higher
- [Ollama](https://ollama.ai/) installed and running
- At least one LLM model pulled in Ollama (e.g., `ollama pull llama2`)

## Installation

### From Source

```bash
git clone <repository-url>
cd summarizer
pip install -e .
```

### With Nix

```bash
nix build
```

## Usage

### Basic Usage

```bash
python3 -m summarizer.summarizer document.txt \
  -i "Summarize this document in 2-3 sentences" \
  -m llama2 \
  -u http://localhost:11434
```

### Using Instruction Files

For complex instructions, you can store them in a file:

```bash
python3 -m summarizer.summarizer document.txt \
  -I instructions.txt \
  -m llama2 \
  -u http://localhost:11434
```

### Advanced Options

```bash
python3 -m summarizer.summarizer document.txt \
  -i "Provide a detailed summary focusing on key findings" \
  -s "Combine these summaries into a cohesive overview" \
  -m llama2 \
  -t refine \
  -c 2000 \
  -o 300 \
  -n 4096 \
  -u http://localhost:11434 \
  -v
```

## Command-Line Options

| Option | Description |
|--------|-------------|
| `filename` | Text document to be summarized (required) |
| `-i, --initial-instructions` | Instructions for initial summarization |
| `-I, --initial-instructions-file` | File containing initial instructions |
| `-s, --merge-instructions` | Instructions for combining summaries |
| `-S, --merge-instructions-file` | File containing merge instructions |
| `-m, --model` | Ollama model to use (or set `OLLAMA_MODEL` env var) |
| `-c, --chunk-size` | Size of text chunks (default: 1900) |
| `-o, --overlap` | Overlap between chunks (default: 256) |
| `-t, --summary-type` | Strategy: `map_reduce` or `refine` (default: map_reduce) |
| `-u, --server` | Ollama server URL (or set `OLLAMA_HOST` env var) |
| `-n, --num-ctx` | Context window size for LLM (default: 2048) |
| `-v, --verbose` | Enable verbose logging output |

## Summarization Strategies

### Map-Reduce (Parallel)
- Summarizes each chunk independently in parallel
- Combines all summaries at the end
- **Faster** for large documents
- Best for documents where sections are independent

### Refine (Sequential)
- Processes chunks sequentially
- Each iteration refines the summary with new information
- **Better coherence** for narrative documents
- Best for documents with continuous narrative

## Environment Variables

Instead of providing options every time, you can set:

```bash
export OLLAMA_HOST=http://localhost:11434
export OLLAMA_MODEL=llama2
```

Then run:

```bash
python3 -m summarizer.summarizer document.txt -i "Summarize this"
```

## Examples

### Summarize a Research Paper

```bash
python3 -m summarizer.summarizer research_paper.txt \
  -i "Summarize this research paper focusing on methodology, findings, and conclusions" \
  -m llama2 \
  -t refine \
  -v
```

### Summarize Meeting Notes

```bash
python3 -m summarizer.summarizer meeting_notes.txt \
  -i "Extract action items and key decisions" \
  -s "Create a unified list of action items" \
  -m mistral \
  -t map_reduce
```

### Summarize with Custom Instructions from File

Create `instructions.txt`:
```
Summarize the following document with these guidelines:
1. Focus on main arguments and conclusions
2. Preserve technical terminology
3. Keep it under 200 words
4. Use bullet points for clarity
```

Then run:
```bash
python3 -m summarizer.summarizer document.txt -I instructions.txt -m llama2
```

## Security

The tool includes built-in security features:

- **Input Validation**: Checks for template injection attempts in instructions
- **Length Limits**: Prevents excessively long instructions (max 10,000 characters)
- **File Validation**: Ensures files exist and are readable before processing
- **Error Handling**: Graceful handling of network failures and invalid models

## Testing

Run the test suite:

```bash
# Install test dependencies
pip install -e ".[test]"

# Run all tests
python3 -m pytest tests/

# Run with coverage
python3 -m pytest --cov=summarizer tests/

# Run specific test file
python3 -m pytest tests/test_validation.py
```

## Troubleshooting

### "error: server must be specified"
- Make sure Ollama is running: `ollama serve`
- Specify the server with `-u` or set `OLLAMA_HOST` environment variable

### "error: pick a model from one of the following options"
- Pull a model first: `ollama pull llama2`
- Or specify an existing model with `-m`

### "error: failed to connect to Ollama server"
- Check that Ollama is running: `curl http://localhost:11434/api/version`
- Verify the server URL is correct

### Template Syntax Errors
- Don't use `{{...}}` or `{%...%}` in your instructions
- These are reserved for internal templating

## Development

### Project Structure

```
summarizer/
├── summarizer/
│   ├── __init__.py
│   └── summarizer.py       # Main application code
├── tests/
│   ├── __init__.py
│   ├── test_validation.py  # Input validation tests
│   ├── test_file_handling.py  # File operation tests
│   └── test_integration.py # Integration tests
├── setup.py
├── pyproject.toml
├── flake.nix              # Nix configuration
└── README.md
```

### Contributing

Contributions are welcome! Please ensure:

1. All tests pass: `python3 -m pytest tests/`
2. Code follows Python conventions (PEP 8)
3. New features include tests
4. Security considerations are addressed

## License

[Add your license here]

## Acknowledgments

- Built with [Ollama](https://ollama.ai/) for local LLM inference
- Uses [LangChain](https://github.com/langchain-ai/langchain) for chain orchestration
