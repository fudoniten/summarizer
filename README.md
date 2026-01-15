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
  -c 6000 \
  -o 400 \
  -n 8192 \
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
| `-c, --chunk-size` | Size of text chunks in characters (default: 6000) |
| `-o, --overlap` | Overlap between chunks in characters (default: 400) |
| `-t, --summary-type` | Strategy: `map_reduce` or `refine` (default: map_reduce) |
| `-u, --server` | Ollama server URL (or set `OLLAMA_HOST` env var) |
| `-n, --num-ctx` | Context window size for LLM in tokens (default: 8192) |
| `-v, --verbose` | Enable verbose logging output |

### Understanding Tokens vs. Characters

**Important**: LLMs work with tokens, not characters. The relationship is approximately:

- **1 token ≈ 4 characters** for English text
- **1 token ≈ 0.75 words** on average

This means:
- 8K token context ≈ 32,000 characters ≈ 6,000 words
- 4K token context ≈ 16,000 characters ≈ 3,000 words

The default chunk size (6000 characters ≈ 1500 tokens) leaves room for:
- The enhanced system prompts (~500-800 tokens)
- User instructions (~200-500 tokens)
- Output generation (~2000-4000 tokens)
- Safety margin for context window

**Adjusting for your model**:
- Check your model's context window: `ollama show <model> | grep context`
- For 4K models: use `-n 4096 -c 3000`
- For 8K models: use `-n 8192 -c 6000` (default)
- For 16K+ models: use `-n 16384 -c 12000`

Always leave at least 40-50% of the context window free for prompts and output.

## Enhanced Default Prompts

This tool includes carefully engineered default prompts that improve output quality:

### Role-Based Prompting
- **Map/Initial phase**: "You are an expert document analyst"
- **Reduce/Refine phase**: "You are an expert synthesis analyst"

Clear role definition helps the LLM understand the expected expertise level and perspective.

### Structured Guidance
Each prompt includes:
- Clear section headers (INSTRUCTIONS, GUIDELINES, REQUIREMENTS)
- Explicit objectives and constraints
- Format expectations
- Edge case handling (incomplete sections, contradictions)

### Key Improvements Over Basic Prompts

**Before** (basic):
```
Summarize text according to these instructions: {instructions}
The text to be summarized is: {text}
```

**After** (enhanced):
```
You are an expert document analyst. Your task is to create a focused summary...

INSTRUCTIONS: {instructions}

IMPORTANT GUIDELINES:
- Focus on extracting the most relevant information
- Maintain accuracy and preserve key details
- Use clear, concise language
[...]
```

**Benefits**:
- More consistent output format
- Better adherence to instructions
- Higher quality summaries out-of-the-box
- Clearer handling of edge cases (incomplete chunks, contradictions)

These prompts work even with simple user instructions like "summarize this", but shine when combined with the detailed instructions from the [Effective Prompting Guide](#effective-prompting-guide).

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

## Effective Prompting Guide

Writing effective prompts is crucial for getting high-quality summaries. This section provides examples and best practices.

### Prompting Best Practices

1. **Be Specific**: Clearly define what you want in the output (length, format, focus areas)
2. **Use Structure**: Organize your instructions with numbered lists or sections
3. **Define the Role**: Tell the LLM what perspective to take (e.g., "You are a technical reviewer")
4. **Specify Format**: If you want bullets, JSON, or specific structure, say so explicitly
5. **Give Examples**: When possible, show an example of desired output format
6. **Set Constraints**: Specify length limits, what to include/exclude, tone

### Task-Specific Prompt Examples

#### 1. Academic Paper Summarization

**Goal**: Extract methodology, findings, and implications from research papers

```bash
python3 -m summarizer.summarizer research_paper.txt \
  -i "You are a research analyst. Create a structured summary with these sections:
1. RESEARCH QUESTION: What problem does this paper address?
2. METHODOLOGY: What approach did the researchers use?
3. KEY FINDINGS: What were the main results? (bullet points)
4. LIMITATIONS: What are the study's limitations?
5. IMPLICATIONS: What does this mean for the field?

Keep the total summary under 400 words. Use clear, academic language." \
  -m llama2 \
  -t refine \
  -c 2000 \
  -n 4096
```

#### 2. Meeting Notes to Action Items

**Goal**: Extract concrete action items with owners and deadlines

```bash
python3 -m summarizer.summarizer meeting_notes.txt \
  -i "Extract all action items, decisions, and deadlines from these meeting notes.
Format each item as:
- ACTION: [what needs to be done]
- OWNER: [who is responsible]
- DEADLINE: [when it's due, or 'Not specified']

If multiple action items exist, list them as separate bullet points.
Ignore general discussion points that don't require action." \
  -s "Combine all action items into a single prioritized list. Remove duplicates.
Group by urgency: URGENT (this week), SOON (this month), LATER (beyond this month)." \
  -m mistral \
  -t map_reduce
```

#### 3. Technical Documentation Condensation

**Goal**: Create concise technical reference from verbose documentation

```bash
python3 -m summarizer.summarizer api_docs.txt \
  -i "You are a technical writer. Create a concise reference guide that includes:
- Core concepts (2-3 sentences each)
- Key API endpoints or functions (name, purpose, key parameters)
- Important warnings or gotchas
- Code examples (preserve any code blocks exactly as written)

Format: Use markdown with ### for sections and - for bullet points.
Length: Aim for 50% reduction from original.
Audience: Experienced developers who need quick reference." \
  -m codellama \
  -t refine \
  -n 8192
```

#### 4. Legal Document Key Points

**Goal**: Extract critical obligations, dates, and terms from legal documents

```bash
python3 -m summarizer.summarizer contract.txt \
  -i "Analyze this legal document and extract:

**PARTIES INVOLVED**: List all parties and their roles

**KEY OBLIGATIONS**: What must each party do?

**IMPORTANT DATES**: Deadlines, effective dates, termination dates

**FINANCIAL TERMS**: Payments, fees, penalties

**TERMINATION CONDITIONS**: Under what conditions can this be terminated?

**RISKS/LIABILITIES**: What are the key risk areas?

Use precise legal language. Cite specific clause numbers when possible." \
  -m mixtral \
  -t refine \
  -n 8192
```

#### 5. Customer Feedback Analysis

**Goal**: Identify themes and sentiment from multiple feedback entries

```bash
python3 -m summarizer.summarizer customer_feedback.txt \
  -i "Analyze this customer feedback and identify:
1. Main themes (what are customers talking about?)
2. Sentiment for each theme (positive/negative/mixed)
3. Specific pain points mentioned
4. Feature requests
5. Urgency level (critical issues vs. nice-to-haves)

Format as a bullet list under each category." \
  -s "Create a unified analysis combining all themes. Rank issues by:
- Frequency (how many customers mentioned it)
- Severity (how much it impacts customers)
Provide a 'TOP 3 PRIORITIES' section at the end." \
  -m llama2 \
  -t map_reduce
```

#### 6. Code Review Summary

**Goal**: Summarize code changes, potential issues, and review feedback

```bash
python3 -m summarizer.summarizer code_review.txt \
  -i "You are a senior software engineer reviewing code changes. Summarize:

CHANGES MADE:
- What was modified and why

CODE QUALITY:
- Strengths of this implementation
- Concerns or potential issues

SECURITY/PERFORMANCE:
- Any security considerations
- Performance implications

RECOMMENDATIONS:
- Must-fix issues (blocking)
- Nice-to-have improvements (non-blocking)

Be constructive and specific. Reference file/line numbers when mentioned." \
  -m codellama \
  -t refine
```

#### 7. News Article Summarization with Bias Detection

**Goal**: Summarize news while identifying potential bias

```bash
python3 -m summarizer.summarizer news_article.txt \
  -i "Summarize this news article objectively. Include:

WHO: Key people and organizations involved
WHAT: What happened (stick to facts)
WHEN/WHERE: Time and location context
WHY: Stated reasons and motivations
IMPACT: Who is affected and how

BIAS INDICATORS:
- Loaded language or emotional appeals
- Missing perspectives or one-sided coverage
- Factual claims vs. opinions

Keep the summary factual and balanced. Distinguish clearly between facts and analysis." \
  -m llama2 \
  -t refine
```

#### 8. Financial Report Executive Summary

**Goal**: Extract key metrics and trends for executives

```bash
python3 -m summarizer.summarizer financial_report.txt \
  -i "Create an executive summary for leadership. Focus on:

KEY METRICS (with numbers):
- Revenue, profit, growth rates
- Compare to previous period and targets

NOTABLE TRENDS:
- What's improving? What's declining?
- Why? (brief explanation)

RISKS & OPPORTUNITIES:
- Top 3 concerns
- Top 3 opportunities

RECOMMENDATIONS:
- What actions should be taken?

Use clear, non-technical language. Include specific numbers. Keep under 300 words." \
  -m mixtral \
  -t map_reduce \
  -c 3000
```

#### 9. Multi-Document Literature Review

**Goal**: Synthesize findings across multiple related documents

Create an instruction file `lit_review_instructions.txt`:

```
You are a research synthesizer. For each document chunk, extract:

1. MAIN ARGUMENT/THESIS: What is this source claiming?
2. EVIDENCE: What data or reasoning supports it?
3. METHODOLOGY: How was this determined? (if applicable)
4. CONTRADICTIONS: Does this conflict with other sources?
5. UNIQUE CONTRIBUTION: What does this add to the topic?

Be objective. Note areas of consensus vs. debate.
```

Create merge instructions `lit_review_merge.txt`:

```
Synthesize all summaries into a coherent literature review:

CONSENSUS FINDINGS: What do most sources agree on?
AREAS OF DEBATE: Where do sources contradict?
RESEARCH GAPS: What questions remain unanswered?
METHODOLOGICAL PATTERNS: What approaches are common?

Organize by theme, not by source. Show the state of knowledge on this topic.
Include a "KEY TAKEAWAYS" section with 3-5 bullet points at the end.
```

Then run:

```bash
python3 -m summarizer.summarizer literature_corpus.txt \
  -I lit_review_instructions.txt \
  -S lit_review_merge.txt \
  -m mixtral \
  -t map_reduce \
  -c 3000 \
  -n 8192
```

### Strategy Selection Guide

Choose your summarization strategy based on document characteristics:

**Use `map_reduce` when**:
- Document has independent sections (reports, compilations, multiple feedback entries)
- Speed is important (processes chunks in parallel)
- Different sections cover different topics
- You want to identify patterns across sections

**Use `refine` when**:
- Document has continuous narrative (articles, papers, stories)
- Coherence across sections is critical
- Later sections reference earlier content
- Building up context sequentially improves quality

### Common Pitfalls to Avoid

❌ **Too Vague**: "Summarize this document"
✅ **Specific**: "Extract the 3 main arguments and supporting evidence for each"

❌ **No Format**: Instructions without structure guidance
✅ **Formatted**: "Use bullet points with bold headers for each section"

❌ **Conflicting Goals**: "Be brief but include every detail"
✅ **Clear Priorities**: "Prioritize key findings over methodology details. Max 200 words."

❌ **Implicit Expectations**: Assuming the LLM knows what you want
✅ **Explicit Instructions**: "List numerical data as-is, don't round. Include units."

### Advanced: Instruction File Templates

For complex recurring tasks, create reusable instruction files:

**template_extraction.txt**:
```
You are a data extraction specialist. From the provided text, extract:

[SPECIFY FIELDS TO EXTRACT]

Output format:
FIELD_NAME: [extracted value or "Not found"]

Rules:
- Preserve exact wording for quotes
- If information is ambiguous, note: "Unclear - [explain]"
- If information is missing, note: "Not mentioned"
- Do not infer or guess
```

**template_transformation.txt**:
```
Transform this content into [TARGET FORMAT].

Source audience: [ORIGINAL AUDIENCE]
Target audience: [NEW AUDIENCE]

Changes needed:
- Tone: [FORMAL/CASUAL/TECHNICAL]
- Detail level: [MORE/LESS DETAILED]
- Focus: [WHAT TO EMPHASIZE]

Preserve: [WHAT MUST STAY THE SAME]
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
